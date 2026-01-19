from django.core.management.base import BaseCommand
from datetime import date
from core.repositories import UnitOfWork


class Command(BaseCommand):
    help = "Демонстрація роботи патерну 'Репозиторій' для аптечної бази даних"

    def handle(self, *args, **options):
        uow = UnitOfWork()

        customer = uow.customers.add(first_name="Іван", last_name="Петренко")
        staff = uow.staff.add(first_name="Марія", last_name="Іванова", position="фармацевт")
        medicine = uow.medicines.add(name="Парацетамол", type="таблетки", price=120.50)

        order = uow.orders.add(
            customer=customer,
            staff=staff,
            order_date=date.today(),
            total_amount=120.50,
        )

        order_item = uow.order_items.add(
            order=order,
            medicine=medicine,
            amount=1,
            price=120.50,
        )

        self.stdout.write("Створено замовлення та повʼязані сутності\n")

        self.stdout.write("=== Усі клієнти ===")
        for c in uow.customers.get_all():
            self.stdout.write(f"{c.customer_id}: {c.first_name} {c.last_name}")

        self.stdout.write("\n=== Усі ліки ===")
        for m in uow.medicines.get_all():
            self.stdout.write(f"{m.medicine_id}: {m.name} ({m.price})")

        self.stdout.write("\n=== Усі замовлення ===")
        for o in uow.orders.get_all():
            self.stdout.write(
                f"{o.order_id}: клієнт {o.customer.first_name}, "
                f"працівник {o.staff.first_name}, сума {o.total_amount}"
            )

        self.stdout.write("\n=== Пошук клієнта за ID ===")
        found = uow.customers.get_by_id(customer.customer_id)
        self.stdout.write(
            f"Знайдено: {found.customer_id} - {found.first_name} {found.last_name}"
        )

        self.stdout.write(self.style.SUCCESS("\nДемонстрацію роботи репозиторіїв завершено."))