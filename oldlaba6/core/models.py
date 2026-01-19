from django.db import models


class Medicine(models.Model):
    medicine_id = models.AutoField(primary_key=True, db_column='MedicineID')
    name = models.CharField(max_length=100, db_column='Name')
    type = models.CharField(max_length=50, null=True, blank=True, db_column='Type')
    price = models.DecimalField(max_digits=10, decimal_places=2, db_column='Price')

    class Meta:
        db_table = 'Medicine'

    def __str__(self):
        return f"{self.name} ({self.price})"


class Customer(models.Model):
    customer_id = models.AutoField(primary_key=True, db_column='CustomerID')
    first_name = models.CharField(max_length=50, db_column='FirstName')
    last_name = models.CharField(max_length=50, db_column='LastName')

    class Meta:
        db_table = 'Customer'

    def __str__(self):
        return f"{self.first_name} {self.last_name}"


class Staff(models.Model):
    staff_id = models.AutoField(primary_key=True, db_column='StaffID')
    first_name = models.CharField(max_length=50, db_column='FirstName')
    last_name = models.CharField(max_length=50, db_column='LastName')
    position = models.CharField(max_length=50, null=True, blank=True, db_column='Position')

    class Meta:
        db_table = 'Staff'

    def __str__(self):
        return f"{self.first_name} {self.last_name} ({self.position})"


class Supplier(models.Model):
    supplier_id = models.AutoField(primary_key=True, db_column='SupplierID')
    name = models.CharField(max_length=45, null=True, blank=True, db_column='Name')

    class Meta:
        db_table = 'Supplier'

    def __str__(self):
        return self.name or f"Supplier #{self.supplier_id}"


class Order(models.Model):
    order_id = models.AutoField(primary_key=True, db_column='OrderID')
    customer = models.ForeignKey(Customer, on_delete=models.CASCADE, db_column='CustomerID')
    staff = models.ForeignKey(Staff, on_delete=models.CASCADE, db_column='StaffID')
    order_date = models.DateField(db_column='OrderDate')
    total_amount = models.DecimalField(
        max_digits=10,
        decimal_places=2,
        null=True,
        blank=True,
        db_column='TotalAmount'
    )

    class Meta:
        db_table = 'Order'

    def __str__(self):
        return f"Order #{self.order_id} ({self.order_date})"


class Storage(models.Model):
    storage_id = models.AutoField(primary_key=True, db_column='StorageID')
    medicine = models.ForeignKey(Medicine, on_delete=models.CASCADE, db_column='MedicineID')
    supplier = models.ForeignKey(Supplier, on_delete=models.CASCADE, db_column='SupplierID')
    amount = models.IntegerField(db_column='Amount')
    expiration_date = models.DateField(null=True, blank=True, db_column='ExpirationDate')
    manufacturer = models.CharField(max_length=100, null=True, blank=True, db_column='Manufacturer')

    class Meta:
        db_table = 'Storage'

    def __str__(self):
        return f"{self.medicine.name} x {self.amount}"


class OrderItem(models.Model):
    order_item_id = models.AutoField(primary_key=True, db_column='OrderItemID')
    order = models.ForeignKey(Order, on_delete=models.CASCADE, db_column='OrderID')
    medicine = models.ForeignKey(Medicine, on_delete=models.CASCADE, db_column='MedicineID')
    amount = models.IntegerField(db_column='Amount')
    price = models.DecimalField(max_digits=10, decimal_places=2, db_column='Price')

    class Meta:
        db_table = 'OrderItem'

    def __str__(self):
        return f"Item #{self.order_item_id} for order #{self.order.order_id}"


class Contact(models.Model):
    contact_id = models.AutoField(primary_key=True, db_column='ContactID')
    staff = models.ForeignKey(
        Staff,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        db_column='StaffID'
    )
    customer = models.ForeignKey(
        Customer,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        db_column='CustomerID'
    )
    supplier = models.ForeignKey(
        Supplier,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        db_column='SupplierID'
    )
    phone = models.CharField(max_length=20, null=True, blank=True, db_column='Phone')
    email = models.CharField(max_length=100, null=True, blank=True, db_column='Email')

    class Meta:
        db_table = 'Contact'

    def __str__(self):
        return self.phone or self.email or f"Contact #{self.contact_id}"