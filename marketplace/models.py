
from django.db import models
from django.contrib.auth import get_user_model
from django.utils import timezone
User = get_user_model()

class Vendor(models.Model):
    name = models.CharField(max_length=200)
    commission_rate = models.DecimalField(max_digits=5, decimal_places=2, default=20)  # percent
    is_active = models.BooleanField(default=True)
    bank_iban = models.CharField(max_length=64, blank=True, null=True)

    def __str__(self):
        return self.name

class Product(models.Model):
    title = models.CharField(max_length=255)
    description = models.TextField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return self.title

class VendorListing(models.Model):
    vendor = models.ForeignKey(Vendor, on_delete=models.CASCADE, related_name="listings")
    product = models.ForeignKey(Product, on_delete=models.CASCADE, related_name="listings")
    price_ex_vat = models.DecimalField(max_digits=10, decimal_places=2)
    moq = models.PositiveIntegerField(default=1)
    lead_time_days = models.PositiveIntegerField(default=3)
    stock = models.PositiveIntegerField(default=100)
    is_active = models.BooleanField(default=True)

    class Meta:
        unique_together = ("vendor", "product")

    def __str__(self):
        return f"{self.product} by {self.vendor}"

class Cart(models.Model):
    session_key = models.CharField(max_length=64, db_index=True)
    created_at = models.DateTimeField(auto_now_add=True)

class CartItem(models.Model):
    cart = models.ForeignKey(Cart, on_delete=models.CASCADE, related_name="items")
    listing = models.ForeignKey(VendorListing, on_delete=models.CASCADE)
    qty = models.PositiveIntegerField(default=1)

    @property
    def line_total(self):
        return self.qty * self.listing.price_ex_vat

class Order(models.Model):
    created_at = models.DateTimeField(auto_now_add=True)
    email = models.EmailField()
    total_ex_vat = models.DecimalField(max_digits=12, decimal_places=2, default=0)
    paid = models.BooleanField(default=False)
    currency = models.CharField(max_length=10, default="USD")

class OrderLine(models.Model):
    order = models.ForeignKey(Order, on_delete=models.CASCADE, related_name="lines")
    listing = models.ForeignKey(VendorListing, on_delete=models.PROTECT)
    qty = models.PositiveIntegerField()
    price_ex_vat = models.DecimalField(max_digits=10, decimal_places=2)
    vendor_commission_rate = models.DecimalField(max_digits=5, decimal_places=2, default=20)

    @property
    def net_amount(self):
        return self.qty * self.price_ex_vat

    @property
    def commission_amount(self):
        return self.net_amount * self.vendor_commission_rate / 100

class VendorOrder(models.Model):
    order = models.ForeignKey(Order, on_delete=models.CASCADE, related_name="vendor_orders")
    vendor = models.ForeignKey(Vendor, on_delete=models.PROTECT)
    amount_net = models.DecimalField(max_digits=12, decimal_places=2, default=0)
    commission_amount = models.DecimalField(max_digits=12, decimal_places=2, default=0)
    net_due = models.DecimalField(max_digits=12, decimal_places=2, default=0)
    status = models.CharField(max_length=20, default="pending")  # pending, fulfilled, paid

class PayoutBatch(models.Model):
    created_at = models.DateTimeField(auto_now_add=True)
    period_start = models.DateField()
    period_end = models.DateField()
    finalized = models.BooleanField(default=False)

class PayoutLine(models.Model):
    batch = models.ForeignKey(PayoutBatch, on_delete=models.CASCADE, related_name="lines")
    vendor = models.ForeignKey(Vendor, on_delete=models.PROTECT)
    amount = models.DecimalField(max_digits=12, decimal_places=2)
    details = models.TextField(blank=True, default="")
