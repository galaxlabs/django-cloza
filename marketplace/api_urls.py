
from django.urls import path
from .api_views import OrderKPIView, VendorSettlementView

urlpatterns = [
    path("kpi/", OrderKPIView.as_view()),
    path("vendor/<int:vendor_id>/settlement/", VendorSettlementView.as_view()),
]
