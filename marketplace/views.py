
from django.shortcuts import render, redirect, get_object_or_404
from django.db import transaction
from django.http import HttpRequest
from .models import Product, VendorListing, Cart, CartItem, Order, OrderLine, VendorOrder, Vendor
from decimal import Decimal

def _get_cart(request: HttpRequest) -> Cart:
    if not request.session.session_key:
        request.session.create()
    sk = request.session.session_key
    cart, _ = Cart.objects.get_or_create(session_key=sk)
    return cart

def product_list(request):
    products = Product.objects.all().prefetch_related("listings", "listings__vendor")
    return render(request, "product_list.html", {"products": products})

def product_detail(request, pk: int):
    product = get_object_or_404(Product, pk=pk)
    offers = VendorListing.objects.filter(product=product, is_active=True, stock__gt=0).select_related("vendor")
    return render(request, "product_detail.html", {"product": product, "offers": offers})

def cart_view(request):
    cart = _get_cart(request)
    items = cart.items.select_related("listing", "listing__vendor", "listing__product")
    subtotal = sum([i.line_total for i in items], Decimal(0))
    return render(request, "cart.html", {"cart": cart, "items": items, "subtotal": subtotal})

def add_to_cart(request, listing_id: int):
    cart = _get_cart(request)
    listing = get_object_or_404(VendorListing, pk=listing_id, is_active=True)
    item, created = CartItem.objects.get_or_create(cart=cart, listing=listing, defaults={"qty": 1})
    if not created:
        item.qty += 1
        item.save()
    return redirect("cart")

def remove_from_cart(request, item_id: int):
    cart = _get_cart(request)
    CartItem.objects.filter(id=item_id, cart=cart).delete()
    return redirect("cart")

@transaction.atomic
def checkout(request):
    cart = _get_cart(request)
    items = list(cart.items.select_related("listing", "listing__vendor"))
    if not items:
        return redirect("home")
    email = request.GET.get("email", "buyer@example.com")
    order = Order.objects.create(email=email, paid=True)  # demo assumes paid
    # create lines
    vendor_groups = {}
    total = Decimal(0)
    for it in items:
        listing = it.listing
        rate = listing.vendor.commission_rate
        ol = OrderLine.objects.create(
            order=order,
            listing=listing,
            qty=it.qty,
            price_ex_vat=listing.price_ex_vat,
            vendor_commission_rate=rate,
        )
        vendor_groups.setdefault(listing.vendor_id, []).append(ol)
        total += ol.net_amount
        # reduce stock for demo
        listing.stock = max(0, listing.stock - it.qty)
        listing.save(update_fields=["stock"])
    order.total_ex_vat = total
    order.save(update_fields=["total_ex_vat"])

    # vendor orders with commissions
    for vendor_id, lines in vendor_groups.items():
        amount_net = sum([l.net_amount for l in lines], Decimal(0))
        commission_amount = sum([l.commission_amount for l in lines], Decimal(0))
        VendorOrder.objects.create(
            order=order,
            vendor_id=vendor_id,
            amount_net=amount_net,
            commission_amount=commission_amount,
            net_due=amount_net - commission_amount,
        )
    # clear cart
    cart.items.all().delete()
    vendor_orders = order.vendor_orders.select_related("vendor").all()
    return render(request, "checkout_success.html", {"order": order, "vendor_orders": vendor_orders})
