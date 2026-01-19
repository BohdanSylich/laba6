from django.contrib import admin
from .models import (
    Customer,
    Staff,
    Supplier,
    Medicine,
    Storage,
    Order,
    OrderItem,
    Contact,
)

admin.site.register(Customer)
admin.site.register(Staff)
admin.site.register(Supplier)
admin.site.register(Medicine)
admin.site.register(Storage)
admin.site.register(Order)
admin.site.register(OrderItem)
admin.site.register(Contact)