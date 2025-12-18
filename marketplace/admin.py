
from django.contrib import admin
from .models import Vendor, Product, VendorListing, Cart, CartItem, Order, OrderLine, VendorOrder, PayoutBatch, PayoutLine

@admin.register(Vendor)
class VendorAdmin(admin.ModelAdmin):
    list_display = ("name", "commission_rate", "is_active")

@admin.register(Product)
class ProductAdmin(admin.ModelAdmin):
    list_display = ("title", "created_at")

@admin.register(VendorListing)
class VendorListingAdmin(admin.ModelAdmin):
    list_display = ("product", "vendor", "price_ex_vat", "stock", "is_active")
    list_filter = ("vendor", "is_active")

admin.site.register(Cart)
admin.site.register(CartItem)
admin.site.register(Order)
admin.site.register(OrderLine)
admin.site.register(VendorOrder)
admin.site.register(PayoutBatch)
admin.site.register(PayoutLine)
