from django.contrib import admin
from django.urls import path, include
from rest_framework.routers import DefaultRouter
from core.analytics_views import SalesByMonthView, TopMedicinesByRevenueView, SalesByStaffView, TopCustomersBySpendView, StorageBySupplierView, LowStockMedicinesView

from core.views import (
    MedicineViewSet,
    CustomerViewSet,
    StaffViewSet,
    SupplierViewSet,
    OrderViewSet,
    StorageViewSet,
    OrderItemViewSet,
    ContactViewSet,
    PharmacyReportView,
    PharmacyDashboardView
)

router = DefaultRouter()
router.register(r'medicines', MedicineViewSet, basename='medicine')
router.register(r'customers', CustomerViewSet, basename='customer')
router.register(r'staff', StaffViewSet, basename='staff')
router.register(r'suppliers', SupplierViewSet, basename='supplier')
router.register(r'orders', OrderViewSet, basename='order')
router.register(r'storage', StorageViewSet, basename='storage')
router.register(r'order-items', OrderItemViewSet, basename='orderitem')
router.register(r'contacts', ContactViewSet, basename='contact')

urlpatterns = [
    path('admin/', admin.site.urls),
    path('api/', include(router.urls)),
    path('api/report/', PharmacyReportView.as_view(), name='pharmacy-report'),
    path('api-auth/', include('rest_framework.urls')),
    path("crm/", include("crm.urls")),
    path('api/analytics/sales-by-month/', SalesByMonthView.as_view(), name='sales-by-month'),
    path('api/analytics/top-medicines/', TopMedicinesByRevenueView.as_view(), name='top-medicines'),
    path("api/analytics/sales-by-staff/", SalesByStaffView.as_view(), name="sales-by-staff"),
    path("api/analytics/top-customers/", TopCustomersBySpendView.as_view(), name="top-customers"),
    path("api/analytics/storage-by-supplier/", StorageBySupplierView.as_view(), name="storage-by-supplier"),
    path("api/analytics/low-stock/", LowStockMedicinesView.as_view(), name="low-stock"),
    path('crm/dashboard/', PharmacyDashboardView.as_view(), name='dashboard'),
]