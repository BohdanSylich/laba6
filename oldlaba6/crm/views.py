from django.shortcuts import render, redirect
from django.urls import reverse_lazy
from django.views.generic import ListView, DetailView, CreateView, UpdateView, DeleteView, View
import plotly.express as px
import pandas as pd
from core.models import Medicine
import requests


class MedicineListView(ListView):
    model = Medicine
    template_name = "crm/medicineList.html"
    context_object_name = "medicines"


class MedicineDetailView(DetailView):
    model = Medicine
    template_name = "crm/medicineDetail.html"
    context_object_name = "medicine"


class MedicineCreateView(CreateView):
    model = Medicine
    fields = ["name", "type", "price"]
    template_name = "crm/medicineForm.html"
    success_url = reverse_lazy("crm:medicine_list")


class MedicineUpdateView(UpdateView):
    model = Medicine
    fields = ["name", "type", "price"]
    template_name = "crm/medicineForm.html"
    success_url = reverse_lazy("crm:medicine_list")


class MedicineDeleteView(DeleteView):
    model = Medicine
    template_name = "crm/medicineConfirmDelete.html"
    success_url = reverse_lazy("crm:medicine_list")


class ExternalMedicineListView(View):
    """
    Отримуємо дані з API колеги (порт 8001),
    нормалізуємо їх під camelCase для шаблону.
    """

    BASE_URL = "http://127.0.0.1:8001/api/medicines/"
    AUTH = ("colleague", "colleague123")

    def _fetch_medicines(self):
        response = requests.get(self.BASE_URL, auth=self.AUTH)
        data = response.json()

        if isinstance(data, dict) and "results" in data:
            items = data["results"]
        else:
            items = data

        normalized = []
        for item in items:
            normalized.append(
                {
                    "medicineId": item.get("medicine_id") or item.get("id"),
                    "medicineName": item.get("name"),
                    "medicineType": item.get("type"),
                    "medicinePrice": item.get("price"),
                }
            )
        return normalized

    def get(self, request):
        medicines = self._fetch_medicines()
        return render(
            request,
            "crm/externalMedicineList.html",
            {"medicines": medicines},
        )

    def post(self, request):
        medicine_id = request.POST.get("medicineId") or request.POST.get("medicine_id")
        if medicine_id:
            url = f"{self.BASE_URL}{medicine_id}/"
            requests.delete(url, auth=self.AUTH)
        return redirect("crm:external_medicine_list")

class PharmacyDashboardView(View):
    BASE = "http://127.0.0.1:8000"

    def get(self, request):
        # Фільтри (можеш міняти дефолти)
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

        # --- Переведення на datetime для поля 'month' ---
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

        # 6) bar: low stock
        fig6 = px.bar(
            low_stock.get("rows", []),
            x="medicine__name",
            y="total_amount",
            title=f"Ліки з низьким залишком (<= {threshold})",
        )

        context = {
            "filters": {
                "limit": limit,
                "min_revenue": min_revenue,
                "min_orders": min_orders,
                "min_spend": min_spend,
                "min_amount": min_amount,
                "threshold": threshold,
            },
            "fig1": fig1.to_html(full_html=False),
            "fig2": fig2.to_html(full_html=False),
            "fig3": fig3.to_html(full_html=False),
            "fig4": fig4.to_html(full_html=False),
            "fig5": fig5.to_html(full_html=False),
            "fig6": fig6.to_html(full_html=False),
        }

        return render(request, "crm/dashboard.html", context)