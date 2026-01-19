import pandas as pd
from django.db.models import F, Sum, DecimalField, ExpressionWrapper
from django.db.models.functions import TruncMonth
from rest_framework.response import Response
from rest_framework.views import APIView
from django.db.models import Count
from rest_framework.permissions import AllowAny
from core.repositories import UnitOfWork


class SalesByMonthView(APIView):

    uow = UnitOfWork()

    def get(self, request):
        revenue_expr = ExpressionWrapper(
            F("amount") * F("price"),
            output_field=DecimalField(max_digits=12, decimal_places=2),
        )

        qs = (
            self.uow.order_items.get_all()
            .annotate(month=TruncMonth("order__order_date"))
            .values("month")
            .annotate(revenue=Sum(revenue_expr), items=Sum("amount"))
            .order_by("month")
        )

        df = pd.DataFrame(list(qs))
        if not df.empty:
            df["revenue"] = df["revenue"].astype(float)

            stats = {
                "revenue_min": float(df["revenue"].min()),
                "revenue_max": float(df["revenue"].max()),
                "revenue_mean": float(df["revenue"].mean()),
                "revenue_median": float(df["revenue"].median()),
            }
        else:
            stats = {
                "revenue_min": 0.0,
                "revenue_max": 0.0,
                "revenue_mean": 0.0,
                "revenue_median": 0.0,
            }

        rows = []
        for r in df.to_dict(orient="records"):
            month_val = r.get("month")
            if hasattr(month_val, "isoformat"):
                r["month"] = month_val.isoformat()
            rows.append(r)

        return Response({"rows": rows, "stats": stats})


class TopMedicinesByRevenueView(APIView):

    uow = UnitOfWork()

    def get(self, request):
        limit = int(request.GET.get("limit", 10))
        min_revenue = float(request.GET.get("min_revenue", 0))

        revenue_expr = ExpressionWrapper(
            F("amount") * F("price"),
            output_field=DecimalField(max_digits=12, decimal_places=2),
        )

        qs = (
            self.uow.order_items.get_all()
            .values("medicine__medicine_id", "medicine__name", "medicine__type")
            .annotate(qty=Sum("amount"), revenue=Sum(revenue_expr))
            .filter(revenue__gte=min_revenue)
            .order_by("-revenue")[:limit]
        )

        df = pd.DataFrame(list(qs))
        if not df.empty:
            df["revenue"] = df["revenue"].astype(float)

            stats = {
                "revenue_min": float(df["revenue"].min()),
                "revenue_max": float(df["revenue"].max()),
                "revenue_mean": float(df["revenue"].mean()),
                "revenue_median": float(df["revenue"].median()),
            }
        else:
            stats = {
                "revenue_min": 0.0,
                "revenue_max": 0.0,
                "revenue_mean": 0.0,
                "revenue_median": 0.0,
            }

        return Response(
            {
                "params": {"limit": limit, "min_revenue": min_revenue},
                "rows": df.to_dict(orient="records"),
                "stats": stats,
            }
        )
    

class SalesByStaffView(APIView):
    permission_classes = [AllowAny]
    uow = UnitOfWork()

    def get(self, request):
        min_orders = int(request.GET.get("min_orders", 0))

        qs = (
            self.uow.orders.get_all()
            .values("staff__staff_id", "staff__first_name", "staff__last_name", "staff__position")
            .annotate(
                orders_count=Count("order_id"),
                revenue=Sum("total_amount"),
            )
            .filter(orders_count__gte=min_orders)
            .order_by("-revenue")
        )

        df = pd.DataFrame(list(qs))
        if not df.empty:
            df["revenue"] = df["revenue"].astype(float)
            df["avg_check"] = df["revenue"] / df["orders_count"]

            stats = {
                "revenue_mean": float(df["revenue"].mean()),
                "avg_check_mean": float(df["avg_check"].mean()),
            }
        else:
            stats = {"revenue_mean": 0.0, "avg_check_mean": 0.0}

        return Response(
            {
                "params": {"min_orders": min_orders},
                "rows": df.to_dict(orient="records"),
                "stats": stats,
            }
        )
    

class TopCustomersBySpendView(APIView):
    permission_classes = [AllowAny]
    uow = UnitOfWork()

    def get(self, request):
        limit = int(request.GET.get("limit", 10))
        min_spend = float(request.GET.get("min_spend", 0))

        qs = (
            self.uow.orders.get_all()
            .values("customer__customer_id", "customer__first_name", "customer__last_name")
            .annotate(
                orders_count=Count("order_id"),
                total_spend=Sum("total_amount"),
            )
            .filter(total_spend__gte=min_spend)
            .order_by("-total_spend")[:limit]
        )

        df = pd.DataFrame(list(qs))
        if not df.empty:
            df["total_spend"] = df["total_spend"].astype(float)
            df["avg_check"] = df["total_spend"] / df["orders_count"]

            stats = {
                "total_spend_mean": float(df["total_spend"].mean()),
                "avg_check_mean": float(df["avg_check"].mean()),
            }
        else:
            stats = {"total_spend_mean": 0.0, "avg_check_mean": 0.0}

        return Response(
            {
                "params": {"limit": limit, "min_spend": min_spend},
                "rows": df.to_dict(orient="records"),
                "stats": stats,
            }
        )
    

class StorageBySupplierView(APIView):
    permission_classes = [AllowAny]
    uow = UnitOfWork()

    def get(self, request):
        min_amount = int(request.GET.get("min_amount", 0))

        qs = (
            self.uow.storage.get_all()
            .values(
                "supplier__supplier_id",
                "supplier__name",
            )
            .annotate(
                total_amount=Sum("amount"),
                positions=Count("storage_id"),
            )
            .filter(total_amount__gte=min_amount)
            .order_by("-total_amount")
        )

        df = pd.DataFrame(list(qs))
        if not df.empty:
            df["total_amount"] = df["total_amount"].astype(int)
            stats = {
                "total_amount_min": int(df["total_amount"].min()),
                "total_amount_max": int(df["total_amount"].max()),
                "total_amount_mean": float(df["total_amount"].mean()),
            }
        else:
            stats = {"total_amount_min": 0, "total_amount_max": 0, "total_amount_mean": 0.0}

        return Response(
            {
                "params": {"min_amount": min_amount},
                "rows": df.to_dict(orient="records"),
                "stats": stats,
            }
        )
    

class LowStockMedicinesView(APIView):
    permission_classes = [AllowAny]
    uow = UnitOfWork()

    def get(self, request):
        threshold = int(request.GET.get("threshold", 10))

        qs = (
            self.uow.storage.get_all()
            .values(
                "medicine__medicine_id",
                "medicine__name",
                "medicine__type",
            )
            .annotate(total_amount=Sum("amount"))
            .filter(total_amount__lte=threshold)    # HAVING (критичний поріг)
            .order_by("total_amount")
        )

        df = pd.DataFrame(list(qs))
        if not df.empty:
            df["total_amount"] = df["total_amount"].astype(int)
            stats = {
                "items_count": int(df.shape[0]),
                "min_amount": int(df["total_amount"].min()),
                "max_amount": int(df["total_amount"].max()),
            }
        else:
            stats = {"items_count": 0, "min_amount": 0, "max_amount": 0}

        return Response(
            {
                "params": {"threshold": threshold},
                "rows": df.to_dict(orient="records"),
                "stats": stats,
            }
        )