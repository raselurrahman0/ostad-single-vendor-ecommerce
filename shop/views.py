import uuid
from decimal import Decimal
import requests
from django import forms
from django.conf import settings
from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.core.paginator import Paginator
from django.db import transaction
from django.shortcuts import get_object_or_404, redirect, render
from django.urls import reverse
from django.views.decorators.csrf import csrf_exempt
from django.views.decorators.http import require_POST
from .models import Order, Product, Transaction

class CheckoutForm(forms.ModelForm):
    class Meta:
        model = Order
        fields = ["full_name", "phone", "address", "city"]

def cart_count(request):
    return {"cart_count": sum(request.session.get("cart", {}).values())}

def cart_items(request):
    cart = request.session.get("cart", {})
    items = [{"product": p, "qty": cart[str(p.pk)], "subtotal": p.price * cart[str(p.pk)]}
             for p in Product.objects.filter(pk__in=cart)]
    return items, sum((i["subtotal"] for i in items), Decimal(0))

def home(request):
    items = Product.objects.filter(featured=True)[:8] or Product.objects.all()[:8]
    return render(request, "shop/home.html", {"products": items})

def products(request):
    qs = Product.objects.all()
    q = request.GET.get("q", "").strip()
    if q:
        qs = qs.filter(name__icontains=q)
    page = Paginator(qs, 8).get_page(request.GET.get("page"))
    return render(request, "shop/products.html", {"products": page, "q": q})

def detail(request, pk):
    return render(request, "shop/detail.html", {"p": get_object_or_404(Product, pk=pk)})

def cart(request):
    items, total = cart_items(request)
    return render(request, "shop/cart.html", {"items": items, "total": total})

@require_POST
def cart_update(request, pk):
    get_object_or_404(Product, pk=pk)
    data = request.session.get("cart", {})
    key = str(pk)
    try:
        qty = int(request.POST["qty"]) if "qty" in request.POST else data.get(key, 0) + 1
    except ValueError:
        qty = 1
    if qty > 0:
        data[key] = min(qty, 99)
    else:
        data.pop(key, None)
    request.session["cart"] = data
    return redirect("cart")

@login_required
def checkout(request):
    items, total = cart_items(request)
    if not items:
        return redirect("cart")
    form = CheckoutForm(request.POST or None)
    if form.is_valid():
        with transaction.atomic():
            order = form.save(commit=False)
            order.user, order.total = request.user, total
            order.save()
            for i in items:
                p = i["product"]
                order.items.create(product=p, name=p.name, price=p.price, quantity=i["qty"])
        request.session["cart"] = {}
        return redirect("order", order.pk)
    return render(request, "shop/checkout.html", {"form": form, "items": items, "total": total})

@login_required
def dashboard(request):
    return render(request, "shop/dashboard.html", {"orders": Order.objects.filter(user=request.user)})

@login_required
def order_detail(request, pk):
    order = get_object_or_404(Order, pk=pk, user=request.user)
    return render(request, "shop/order.html", {"order": order})

@login_required
@require_POST
def pay(request, pk):
    order = get_object_or_404(Order, pk=pk, user=request.user, status="Pending")
    tran = Transaction.objects.create(order=order, tran_id=uuid.uuid4().hex, amount=order.total)
    url = lambda r: request.build_absolute_uri(reverse("payment", args=[r]))
    data = {
        "store_id": settings.SSLC_STORE_ID, "store_passwd": settings.SSLC_STORE_PASSWORD,
        "total_amount": str(order.total), "currency": "BDT", "tran_id": tran.tran_id,
        "success_url": url("success"), "fail_url": url("fail"),
        "cancel_url": url("cancel"), "ipn_url": url("ipn"),
        "cus_name": order.full_name, "cus_email": request.user.email or "customer@example.com",
        "cus_phone": order.phone, "cus_add1": order.address, "cus_city": order.city,
        "cus_country": "Bangladesh", "shipping_method": "NO", "num_of_item": order.items.count(),
        "product_name": f"Order {order.pk}", "product_category": "general",
        "product_profile": "general",
    }
    try:
        res = requests.post(settings.SSLC_BASE + "/gwprocess/v4/api.php", data=data, timeout=30).json()
    except (requests.RequestException, ValueError):
        res = {}
    if res.get("status") == "SUCCESS":
        return redirect(res["GatewayPageURL"])
    messages.error(request, "Payment could not start. " + res.get("failedreason", "Please try again."))
    return redirect("order", order.pk)

def validate(tran, val_id):
    """Ask SSLCommerz directly; never trust the callback data."""
    try:
        res = requests.get(settings.SSLC_BASE + "/validator/api/validationserverAPI.php", params={
            "val_id": val_id, "store_id": settings.SSLC_STORE_ID,
            "store_passwd": settings.SSLC_STORE_PASSWORD, "format": "json"}, timeout=30).json()
        ok = (res.get("status") in ("VALID", "VALIDATED") and res.get("tran_id") == tran.tran_id
              and Decimal(res.get("currency_amount", "0")) == tran.amount
              and res.get("currency_type") == "BDT")
    except (requests.RequestException, ValueError, ArithmeticError):
        return False, {}
    return ok, res

@csrf_exempt
@require_POST
def payment_callback(request, result):
    tran = get_object_or_404(Transaction, tran_id=request.POST.get("tran_id"))
    order = tran.order
    if tran.status != "VALID":
        if result in ("success", "ipn") and request.POST.get("val_id"):
            ok, res = validate(tran, request.POST["val_id"])
            if ok:
                tran.status, tran.response = "VALID", res
                tran.val_id = res.get("val_id", "")
                tran.bank_tran_id = res.get("bank_tran_id", "")
                tran.card_type = res.get("card_type", "")
                order.payment_status = "Paid"
                if order.status == "Pending":
                    order.status = "Paid"
                order.save()
        elif result in ("fail", "cancel"):
            tran.status = "FAILED" if result == "fail" else "CANCELLED"
            tran.response = request.POST.dict()
            if order.payment_status != "Paid":
                order.payment_status = "Failed" if result == "fail" else "Cancelled"
                order.save()
        tran.save()
    return redirect("order", order.pk)
