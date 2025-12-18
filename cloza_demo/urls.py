
from django.contrib import admin
from django.urls import path, include
from marketplace import views as mviews

urlpatterns = [
    path("admin/", admin.site.urls),
    path("", mviews.product_list, name="home"),
    path("product/<int:pk>/", mviews.product_detail, name="product_detail"),
    path("cart/", mviews.cart_view, name="cart"),
    path("cart/add/<int:listing_id>/", mviews.add_to_cart, name="add_to_cart"),
    path("cart/remove/<int:item_id>/", mviews.remove_from_cart, name="remove_from_cart"),
    path("checkout/", mviews.checkout, name="checkout"),
    path("api/", include("marketplace.api_urls")),
]
