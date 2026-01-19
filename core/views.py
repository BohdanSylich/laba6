from django.db.models import Sum
from django.shortcuts import render
from django.views import View
import pandas as pd
import plotly.express as px
import requests
from rest_framework import viewsets, status
from rest_framework.response import Response
from rest_framework.views import APIView
from core.repositories import UnitOfWork
from core.serializers import (
    MedicineSerializer,
    CustomerSerializer,
    StaffSerializer,
    SupplierSerializer,
    OrderSerializer,
    StorageSerializer,
    OrderItemSerializer,
    ContactSerializer,
)


class BaseCRUDViewSet(viewsets.ViewSet):
    uow = UnitOfWork()
    repo_name = None
    serializer_class = None

    @property
    def repo(self):
        return getattr(self.uow, self.repo_name)

    def list(self, request):
        objs = self.repo.get_all()
        serializer = self.serializer_class(objs, many=True)
        return Response(serializer.data)

    def retrieve(self, request, pk=None):
        obj = self.repo.get_by_id(pk)
        if not obj:
            return Response({"detail": "Not found"}, status=status.HTTP_404_NOT_FOUND)
        serializer = self.serializer_class(obj)
        return Response(serializer.data)

    def create(self, request):
        serializer = self.serializer_class(data=request.data)
        if serializer.is_valid():
            obj = self.repo.add(**serializer.validated_data)
            out = self.serializer_class(obj)
            return Response(out.data, status=status.HTTP_201_CREATED)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

    def update(self, request, pk=None):
        serializer = self.serializer_class(data=request.data)
        if serializer.is_valid():
            obj = self.repo.update(pk, **serializer.validated_data)
            out = self.serializer_class(obj)
            return Response(out.data)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

    def destroy(self, request, pk=None):
        obj = self.repo.get_by_id(pk)
        if not obj:
            return Response({"detail": "Not found"}, status=status.HTTP_404_NOT_FOUND)
        self.repo.delete(pk)
        return Response(status=status.HTTP_204_NO_CONTENT)


class MedicineViewSet(BaseCRUDViewSet):
    repo_name = "medicines"
    serializer_class = MedicineSerializer


class CustomerViewSet(BaseCRUDViewSet):
    repo_name = "customers"
    serializer_class = CustomerSerializer


class StaffViewSet(BaseCRUDViewSet):
    repo_name = "staff"
    serializer_class = StaffSerializer


class SupplierViewSet(BaseCRUDViewSet):
    repo_name = "suppliers"
    serializer_class = SupplierSerializer


class OrderViewSet(BaseCRUDViewSet):
    repo_name = "orders"
    serializer_class = OrderSerializer


class StorageViewSet(BaseCRUDViewSet):
    repo_name = "storage"
    serializer_class = StorageSerializer


class OrderItemViewSet(BaseCRUDViewSet):
    repo_name = "order_items"
    serializer_class = OrderItemSerializer


class ContactViewSet(BaseCRUDViewSet):
    repo_name = "contacts"
    serializer_class = ContactSerializer


class PharmacyReportView(APIView):
    """
    Агрегований звіт по аптеці в форматі JSON.
    """
    uow = UnitOfWork()

    def get(self, request):
        orders_qs = self.uow.orders.get_all()
        total_orders = orders_qs.count()
        total_income = orders_qs.aggregate(total=Sum("total_amount"))["total"] or 0

        best_medicines = (
            self.uow.order_items.get_all()
            .values("medicine__medicine_id", "medicine__name")
            .annotate(total_amount=Sum("amount"))
            .order_by("-total_amount")[:5]
        )

        data = {
            "total_orders": total_orders,
            "total_income": float(total_income),
            "top_medicines": list(best_medicines),
        }
        return Response(data)


class PharmacyDashboardView(View):
    BASE = "http://127.0.0.1:8000"

    def get(self, request):
        limit = int(request.GET.get("limit", 10))
        min_revenue = float(request.GET.get("min_revenue", 0))
        min_orders = int(request.GET.get("min_orders", 0))
        min_spend = float(request.GET.get("min_spend", 0))
        min_amount = int(request.GET.get("min_amount", 0))
        threshold = int(request.GET.get("threshold", 10))

        # 1) Sales by month
        sales_by_month = requests.get(f"{self.BASE}/api/analytics/sales-by-month/").json()

        # 2) Top medicines
        top_meds = requests.get(
            f"{self.BASE}/api/analytics/top-medicines/",
            params={"limit": limit, "min_revenue": min_revenue},
        ).json()

        # 3) Sales by staff
        by_staff = requests.get(
            f"{self.BASE}/api/analytics/sales-by-staff/",
            params={"min_orders": min_orders},
        ).json()

        # 4) Top customers
        top_customers = requests.get(
            f"{self.BASE}/api/analytics/top-customers/",
            params={"limit": limit, "min_spend": min_spend},
        ).json()

        # 5) Storage by supplier
        storage_by_supplier = requests.get(
            f"{self.BASE}/api/analytics/storage-by-supplier/",
            params={"min_amount": min_amount},
        ).json()

        # 6) Low stock
        low_stock = requests.get(
            f"{self.BASE}/api/analytics/low-stock/",
            params={"threshold": threshold},
        ).json()

        revenue_stats = sales_by_month.get("stats", {})
        staff_stats = by_staff.get("stats", {})
        customers_stats = top_customers.get("stats", {})
        low_stock_stats = low_stock.get("stats", {})

        kpis = {
            "revenue_mean": revenue_stats.get("revenue_mean"),
            "revenue_max": revenue_stats.get("revenue_max"),
            "staff_avg_check_mean": staff_stats.get("avg_check_mean"),
            "customers_avg_check_mean": customers_stats.get("avg_check_mean"),
            "low_stock_items": low_stock_stats.get("items_count"),
        }

        df = pd.DataFrame(sales_by_month.get("rows", []))
        if not df.empty:
            # Перетворення 'month' на тип datetime
            df["month"] = pd.to_datetime(df["month"])

        # 1) line: виручка по місяцях
        fig1 = px.line(
            df,
            x="month",
            y="revenue",
            title="Виручка по місяцях",
            markers=True,
        )

        # 2) bar: топ ліків по виручці
        fig2 = px.bar(
            top_meds.get("rows", []),
            x="medicine__name",
            y="revenue",
            title="Топ ліків по виручці",
        )

        # 3) bar: виручка по співробітниках
        fig3 = px.bar(
            by_staff.get("rows", []),
            x="staff__last_name",
            y="revenue",
            title="Виручка по співробітниках",
        )

        # 4) bar: топ клієнтів по витратах
        fig4 = px.bar(
            top_customers.get("rows", []),
            x="customer__last_name",
            y="total_spend",
            title="Топ клієнтів по витратах",
        )

        # 5) pie: склад по постачальниках
        fig5 = px.pie(
            storage_by_supplier.get("rows", []),
            names="supplier__name",
            values="total_amount",
            title="Частка складу по постачальниках",
        )

        low_stock_rows = low_stock.get("rows", [])
        fig6_html = ""
        if low_stock_rows:
            x_key = "medicine__name"
            if low_stock_rows and isinstance(low_stock_rows[0], dict) and "medicine_name" in low_stock_rows[0]:
                x_key = "medicine_name"
            fig6 = px.bar(
                low_stock_rows,
                x=x_key,
                y="total_amount",
                title=f"Ліки з низьким залишком (<= {threshold})",
            )
            fig6_html = fig6.to_html(full_html=False, include_plotlyjs=False)
        else:
            fig6_html = "<p>Немає ліків з низьким залишком для цього threshold.</p>"

        context = {
            "filters": {
                "limit": limit,
                "min_revenue": min_revenue,
                "min_orders": min_orders,
                "min_spend": min_spend,
                "min_amount": min_amount,
                "threshold": threshold,
            },
            "kpis": kpis,
            "fig1": fig1.to_html(full_html=False, include_plotlyjs=False),
            "fig2": fig2.to_html(full_html=False, include_plotlyjs=False),
            "fig3": fig3.to_html(full_html=False, include_plotlyjs=False),
            "fig4": fig4.to_html(full_html=False, include_plotlyjs=False),
            "fig5": fig5.to_html(full_html=False, include_plotlyjs=False),
            "fig6": fig6_html,
        }

        return render(request, "crm/dashboard.html", context)