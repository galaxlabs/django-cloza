
from django.core.management.base import BaseCommand
from django.contrib.auth import get_user_model
from marketplace.models import Vendor, Product, VendorListing

class Command(BaseCommand):
    help = "Seed demo data (vendors, products, listings) and admin user"

    def handle(self, *args, **kwargs):
        User = get_user_model()
        if not User.objects.filter(username="admin").exists():
            User.objects.create_superuser("admin", "admin@example.com", "admin123")
            self.stdout.write(self.style.SUCCESS("Created admin user (admin / admin123)"))
        # Vendors
        v1, _ = Vendor.objects.get_or_create(name="Kora Beauty", defaults={"commission_rate": 22})
        v2, _ = Vendor.objects.get_or_create(name="Afro Essentials", defaults={"commission_rate": 20})
        v3, _ = Vendor.objects.get_or_create(name="Nubian Textiles", defaults={"commission_rate": 25})

        # Products
        p1, _ = Product.objects.get_or_create(title="Shea Butter 250ml", defaults={"description":"Raw shea butter"})
        p2, _ = Product.objects.get_or_create(title="Cocoa Hair Oil 100ml", defaults={"description":"Nourishing hair oil"})
        p3, _ = Product.objects.get_or_create(title="Ankara Scarf", defaults={"description":"Premium cotton scarf"})

        # Listings
        VendorListing.objects.get_or_create(vendor=v1, product=p1, defaults={"price_ex_vat": 6.50, "moq": 3, "lead_time_days": 4, "stock": 50})
        VendorListing.objects.get_or_create(vendor=v2, product=p1, defaults={"price_ex_vat": 6.20, "moq": 5, "lead_time_days": 3, "stock": 80})
        VendorListing.objects.get_or_create(vendor=v2, product=p2, defaults={"price_ex_vat": 4.80, "moq": 2, "lead_time_days": 2, "stock": 60})
        VendorListing.objects.get_or_create(vendor=v3, product=p3, defaults={"price_ex_vat": 9.90, "moq": 1, "lead_time_days": 5, "stock": 40})

        self.stdout.write(self.style.SUCCESS("Seeded vendors, products, and listings."))
