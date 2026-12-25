from django.conf import settings
from django.conf.urls.static import static
from django.contrib import admin
from django.urls import include, path
from shop import views as v

urlpatterns = [
    path("admin/", admin.site.urls),
    path("accounts/", include("allauth.urls")),
    path("", v.home, name="home"),
    path("products/", v.products, name="products"),
    path("products/<int:pk>/", v.detail, name="detail"),
    path("cart/", v.cart, name="cart"),
    path("cart/<int:pk>/", v.cart_update, name="cart_update"),
    path("checkout/", v.checkout, name="checkout"),
    path("dashboard/", v.dashboard, name="dashboard"),
    path("orders/<int:pk>/", v.order_detail, name="order"),
    path("orders/<int:pk>/pay/", v.pay, name="pay"),
    path("payment/<str:result>/", v.payment_callback, name="payment"),
] + static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
