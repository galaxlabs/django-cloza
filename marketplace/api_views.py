
from rest_framework.views import APIView
from rest_framework.response import Response
from django.db.models import Sum, F
from .models import Order, VendorOrder

class OrderKPIView(APIView):
    def get(self, request):
        gmV = Order.objects.aggregate(total=Sum("total_ex_vat"))["total"] or 0
        take_rate = VendorOrder.objects.aggregate(take=Sum("commission_amount"))["take"] or 0
        return Response({
            "gmv": float(gmV),
            "take_rate_amount": float(take_rate),
        })

class VendorSettlementView(APIView):
    def get(self, request, vendor_id: int):
        qs = VendorOrder.objects.filter(vendor_id=vendor_id, status="pending")
        amount = qs.aggregate(net_due=Sum("net_due"))["net_due"] or 0
        return Response({"vendor_id": vendor_id, "pending_net_due": float(amount)})
