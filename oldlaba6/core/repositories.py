from core.models import (
    Medicine,
    Customer,
    Staff,
    Supplier,
    Order,
    Storage,
    OrderItem,
    Contact,
)


class BaseRepository:
    """Базовий репозиторій з типовими методами."""

    model = None

    def get_all(self):
        return self.model.objects.all()

    def get_by_id(self, obj_id: int):
        return self.model.objects.filter(pk=obj_id).first()

    def add(self, **data):
        obj = self.model.objects.create(**data)
        return obj

    def update(self, obj_id: int, **data):
        self.model.objects.filter(pk=obj_id).update(**data)
        return self.model.objects.get(pk=obj_id)

    def delete(self, obj_id: int):
        self.model.objects.filter(pk=obj_id).delete()


class MedicineRepository(BaseRepository):
    model = Medicine


class CustomerRepository(BaseRepository):
    model = Customer


class StaffRepository(BaseRepository):
    model = Staff


class SupplierRepository(BaseRepository):
    model = Supplier


class OrderRepository(BaseRepository):
    model = Order

    def get_by_customer(self, customer_id: int):
        return self.model.objects.filter(customer_id=customer_id)


class StorageRepository(BaseRepository):
    model = Storage


class OrderItemRepository(BaseRepository):
    model = OrderItem

    def get_by_order(self, order_id: int):
        return self.model.objects.filter(order_id=order_id)


class ContactRepository(BaseRepository):
    model = Contact


class UnitOfWork:
    """
    Єдина точка доступу до всіх репозиторіїв (Unit of Work / фасад).
    """

    def __init__(self):
        self.medicines = MedicineRepository()
        self.customers = CustomerRepository()
        self.staff = StaffRepository()
        self.suppliers = SupplierRepository()
        self.orders = OrderRepository()
        self.storage = StorageRepository()
        self.order_items = OrderItemRepository()
        self.contacts = ContactRepository()