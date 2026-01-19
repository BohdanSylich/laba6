from django.urls import path
from . import views

app_name = "crm"

urlpatterns = [
    path("medicines/", views.MedicineListView.as_view(), name="medicine_list"),
    path("medicines/<int:pk>/", views.MedicineDetailView.as_view(), name="medicine_detail"),
    path("medicines/create/", views.MedicineCreateView.as_view(), name="medicine_create"),
    path("medicines/<int:pk>/edit/", views.MedicineUpdateView.as_view(), name="medicine_edit"),
    path("medicines/<int:pk>/delete/", views.MedicineDeleteView.as_view(), name="medicine_delete"),
    path("external/medicines/", views.ExternalMedicineListView.as_view(), name="external_medicine_list"),
]