from django.contrib import admin
from .models import Order, OrderItem, Product, Transaction

@admin.register(Product)
class ProductAdmin(admin.ModelAdmin):
    list_display = ("name", "price", "featured", "created")
    list_editable = ("price", "featured")
    search_fields = ("name",)

class ItemInline(admin.TabularInline):
    model = OrderItem
    extra = 0
    readonly_fields = ("product", "name", "price", "quantity")

@admin.register(Order)
class OrderAdmin(admin.ModelAdmin):
    list_display = ("id", "user", "total", "status", "payment_status", "created")
    list_editable = ("status",)
    list_filter = ("status", "payment_status")
    readonly_fields = ("total", "payment_status")
    inlines = [ItemInline]

@admin.register(Transaction)
class TransactionAdmin(admin.ModelAdmin):
    list_display = ("tran_id", "order", "amount", "status", "card_type", "created")
    readonly_fields = [f.name for f in Transaction._meta.fields]
