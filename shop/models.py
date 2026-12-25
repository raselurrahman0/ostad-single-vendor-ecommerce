from django.conf import settings
from django.db import models
from django.core.validators import MinValueValidator

class Product(models.Model):
    name = models.CharField(max_length=150)
    description = models.TextField(blank=True)
    price = models.DecimalField(max_digits=10, decimal_places=2, validators=[MinValueValidator(1)])
    image = models.ImageField(upload_to="products/", blank=True)
    featured = models.BooleanField(default=False)
    created = models.DateTimeField(auto_now_add=True)
    class Meta:
        ordering = ["-created"]
    def __str__(self):
        return self.name

class Order(models.Model):
    STATUS = [(s, s) for s in ("Pending", "Paid", "Delivered", "Cancelled")]
    PAYMENT = [(s, s) for s in ("Unpaid", "Paid", "Failed", "Cancelled")]
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE)
    full_name = models.CharField(max_length=100)
    phone = models.CharField(max_length=20)
    address = models.CharField(max_length=250)
    city = models.CharField(max_length=60)
    total = models.DecimalField(max_digits=12, decimal_places=2, default=0)
    status = models.CharField(max_length=10, choices=STATUS, default="Pending")
    payment_status = models.CharField(max_length=10, choices=PAYMENT, default="Unpaid")
    created = models.DateTimeField(auto_now_add=True)
    class Meta:
        ordering = ["-created"]
    def __str__(self):
        return f"Order #{self.pk}"

class OrderItem(models.Model):
    order = models.ForeignKey(Order, related_name="items", on_delete=models.CASCADE)
    product = models.ForeignKey(Product, null=True, blank=True, on_delete=models.SET_NULL)
    name = models.CharField(max_length=150)
    price = models.DecimalField(max_digits=10, decimal_places=2)
    quantity = models.PositiveIntegerField()
    @property
    def subtotal(self):
        return self.price * self.quantity

class Transaction(models.Model):
    order = models.ForeignKey(Order, related_name="transactions", on_delete=models.CASCADE)
    tran_id = models.CharField(max_length=40, unique=True)
    amount = models.DecimalField(max_digits=12, decimal_places=2)
    status = models.CharField(max_length=20, default="INITIATED")
    val_id = models.CharField(max_length=100, blank=True)
    bank_tran_id = models.CharField(max_length=100, blank=True)
    card_type = models.CharField(max_length=60, blank=True)
    response = models.JSONField(default=dict, blank=True)
    created = models.DateTimeField(auto_now_add=True)
    def __str__(self):
        return self.tran_id
