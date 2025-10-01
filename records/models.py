
from django.db import models
from django.contrib.auth.models import User
from django.core.validators import MinValueValidator
from django.utils import timezone
from decimal import Decimal

class Graveyard(models.Model):
    name = models.CharField(max_length=100)
    number = models.CharField(max_length=20)
    location = models.TextField(blank=True, default='', help_text="Physical address or location description")
    total_capacity = models.IntegerField(default=0, help_text="Total number of grave stands")
    created_at = models.DateTimeField(default=timezone.now)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return f"{self.name} ({self.number})"

    class Meta:
        unique_together = ['name', 'number']
        verbose_name_plural = "Graveyards"

    def get_occupied_count(self):
        """Get number of occupied grave stands"""
        return self.grave_stands.filter(status='occupied').count()

    def get_available_count(self):
        """Get number of available grave stands"""
        return self.grave_stands.filter(status='available').count()

    def get_reserved_count(self):
        """Get number of reserved grave stands"""
        return self.grave_stands.filter(status='reserved').count()

    def get_utilization_percentage(self):
        """Calculate utilization percentage"""
        total = self.grave_stands.count()
        if total == 0:
            return 0
        occupied = self.get_occupied_count()
        return round((occupied / total) * 100, 2)


class GraveStand(models.Model):
    STATUS_CHOICES = [
        ('available', 'Available'),
        ('reserved', 'Reserved'),
        ('occupied', 'Occupied'),
    ]

    stand_number = models.CharField(max_length=50, unique=True)
    section = models.CharField(max_length=100)
    size = models.CharField(max_length=50, help_text="e.g., Single, Double, Family")
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='available')
    price = models.DecimalField(max_digits=10, decimal_places=2, validators=[MinValueValidator(Decimal('0.01'))])
    graveyard = models.ForeignKey(Graveyard, on_delete=models.CASCADE, related_name='grave_stands')
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return f"{self.stand_number} - {self.section} ({self.status})"

    class Meta:
        ordering = ['section', 'stand_number']


class Informant(models.Model):
    name = models.CharField(max_length=200)
    contact = models.CharField(max_length=100, help_text="Phone or Email")
    relation = models.CharField(max_length=100, help_text="Relationship to deceased")
    id_number = models.CharField(max_length=50, blank=True)
    address = models.TextField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.name} ({self.relation})"


class Deceased(models.Model):
    name = models.CharField(max_length=100)
    date_of_birth = models.DateField(null=True, blank=True)
    date_of_death = models.DateField()
    id_number = models.CharField(max_length=50, unique=True, help_text="National ID or Passport")
    cause_of_death = models.TextField()
    graveyard = models.ForeignKey(Graveyard, on_delete=models.CASCADE)
    grave_stand = models.OneToOneField(GraveStand, on_delete=models.SET_NULL, null=True, blank=True, related_name='deceased_person')
    informant = models.ForeignKey(Informant, on_delete=models.SET_NULL, null=True, blank=True, related_name='deceased_persons')
    burial_date = models.DateField(null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return f"{self.name} (ID: {self.id_number})"

    class Meta:
        verbose_name_plural = "Deceased"
        ordering = ['-date_of_death']

    def save(self, *args, **kwargs):
        # Auto-mark grave stand as occupied when assigned
        if self.grave_stand and self.grave_stand.status != 'occupied':
            self.grave_stand.status = 'occupied'
            self.grave_stand.save()
        super().save(*args, **kwargs)


class Activity(models.Model):
    ACTIVITY_CHOICES = [
        ('tombstone_installation', 'Tombstone Installation'),
        ('renewal', 'Renewal'),
    ]
    deceased = models.ForeignKey(Deceased, on_delete=models.CASCADE)
    activity_type = models.CharField(max_length=30, choices=ACTIVITY_CHOICES)
    activity_date = models.DateField()

    def __str__(self):
        return f"{self.get_activity_type_display()} - {self.deceased.name}"

    class Meta:
        verbose_name_plural = "Activities"


class Quote(models.Model):
    STATUS_CHOICES = [
        ('pending', 'Pending'),
        ('accepted', 'Accepted'),
        ('rejected', 'Rejected'),
        ('expired', 'Expired'),
    ]

    quote_number = models.CharField(max_length=50, unique=True, editable=False)
    informant = models.ForeignKey(Informant, on_delete=models.CASCADE, related_name='quotes')
    grave_stand = models.ForeignKey(GraveStand, on_delete=models.CASCADE)
    amount = models.DecimalField(max_digits=10, decimal_places=2)
    additional_fees = models.DecimalField(max_digits=10, decimal_places=2, default=0)
    notes = models.TextField(blank=True)
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='pending')
    valid_until = models.DateField()
    created_by = models.ForeignKey(User, on_delete=models.SET_NULL, null=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return f"Quote {self.quote_number} - {self.informant.name}"

    @property
    def total_amount(self):
        """Calculate total including line items"""
        line_items_total = sum(item.total for item in self.line_items.all())
        return self.amount + self.additional_fees + line_items_total

    @property
    def subtotal(self):
        """Base amount plus line items"""
        line_items_total = sum(item.total for item in self.line_items.all())
        return self.amount + line_items_total

    def save(self, *args, **kwargs):
        if not self.quote_number:
            from django.utils import timezone
            timestamp = timezone.now().strftime('%Y%m%d%H%M%S')
            self.quote_number = f"QT-{timestamp}"
        super().save(*args, **kwargs)


class QuoteLineItem(models.Model):
    """Line items for quotes - allows itemized charges"""
    quote = models.ForeignKey(Quote, on_delete=models.CASCADE, related_name='line_items')
    description = models.CharField(max_length=200, help_text="e.g., Normal Charge, Additional Charge, Service Fee")
    quantity = models.IntegerField(default=1, validators=[MinValueValidator(1)])
    unit_price = models.DecimalField(max_digits=10, decimal_places=2, validators=[MinValueValidator(Decimal('0.01'))])

    @property
    def total(self):
        return self.quantity * self.unit_price

    def __str__(self):
        return f"{self.description} - {self.quote.quote_number}"

    class Meta:
        ordering = ['id']


class Invoice(models.Model):
    STATUS_CHOICES = [
        ('pending', 'Pending'),
        ('paid', 'Paid'),
        ('overdue', 'Overdue'),
        ('cancelled', 'Cancelled'),
    ]

    invoice_number = models.CharField(max_length=50, unique=True, editable=False)
    quote = models.OneToOneField(Quote, on_delete=models.SET_NULL, null=True, blank=True, related_name='invoice')
    informant = models.ForeignKey(Informant, on_delete=models.CASCADE, related_name='invoices')
    deceased = models.ForeignKey(Deceased, on_delete=models.CASCADE, related_name='invoices', null=True, blank=True)
    amount = models.DecimalField(max_digits=10, decimal_places=2)
    additional_fees = models.DecimalField(max_digits=10, decimal_places=2, default=0)
    tax = models.DecimalField(max_digits=10, decimal_places=2, default=0)
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='pending')
    due_date = models.DateField()
    notes = models.TextField(blank=True)
    created_by = models.ForeignKey(User, on_delete=models.SET_NULL, null=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return f"Invoice {self.invoice_number} - {self.informant.name}"

    @property
    def total_amount(self):
        """Calculate total including line items"""
        line_items_total = sum(item.total for item in self.line_items.all())
        return self.amount + self.additional_fees + self.tax + line_items_total

    @property
    def subtotal(self):
        """Base amount plus line items"""
        line_items_total = sum(item.total for item in self.line_items.all())
        return self.amount + line_items_total

    @property
    def amount_paid(self):
        return sum(t.amount for t in self.transactions.filter(status='completed'))

    @property
    def balance(self):
        return self.total_amount - self.amount_paid

    def save(self, *args, **kwargs):
        if not self.invoice_number:
            from django.utils import timezone
            timestamp = timezone.now().strftime('%Y%m%d%H%M%S')
            self.invoice_number = f"INV-{timestamp}"
        super().save(*args, **kwargs)


class InvoiceLineItem(models.Model):
    """Line items for invoices - allows itemized charges"""
    invoice = models.ForeignKey(Invoice, on_delete=models.CASCADE, related_name='line_items')
    description = models.CharField(max_length=200, help_text="e.g., Normal Charge, Additional Charge, Service Fee")
    quantity = models.IntegerField(default=1, validators=[MinValueValidator(1)])
    unit_price = models.DecimalField(max_digits=10, decimal_places=2, validators=[MinValueValidator(Decimal('0.01'))])

    @property
    def total(self):
        return self.quantity * self.unit_price

    def __str__(self):
        return f"{self.description} - {self.invoice.invoice_number}"

    class Meta:
        ordering = ['id']


class Transaction(models.Model):
    STATUS_CHOICES = [
        ('pending', 'Pending'),
        ('completed', 'Completed'),
        ('failed', 'Failed'),
        ('refunded', 'Refunded'),
    ]

    PAYMENT_METHOD_CHOICES = [
        ('cash', 'Cash'),
        ('card', 'Card'),
        ('bank_transfer', 'Bank Transfer'),
        ('mobile_money', 'Mobile Money'),
        ('cheque', 'Cheque'),
    ]

    transaction_number = models.CharField(max_length=50, unique=True, editable=False)
    invoice = models.ForeignKey(Invoice, on_delete=models.CASCADE, related_name='transactions')
    amount = models.DecimalField(max_digits=10, decimal_places=2, validators=[MinValueValidator(Decimal('0.01'))])
    payment_method = models.CharField(max_length=20, choices=PAYMENT_METHOD_CHOICES)
    reference_number = models.CharField(max_length=100, blank=True)
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='pending')
    notes = models.TextField(blank=True)
    processed_by = models.ForeignKey(User, on_delete=models.SET_NULL, null=True)
    transaction_date = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return f"Transaction {self.transaction_number} - {self.amount}"

    def save(self, *args, **kwargs):
        if not self.transaction_number:
            from django.utils import timezone
            timestamp = timezone.now().strftime('%Y%m%d%H%M%S')
            import random
            self.transaction_number = f"TXN-{timestamp}-{random.randint(1000, 9999)}"

        # Update invoice status based on payment
        super().save(*args, **kwargs)
        if self.status == 'completed' and self.invoice:
            if self.invoice.balance <= 0:
                self.invoice.status = 'paid'
                self.invoice.save()


class SearchLog(models.Model):
    query = models.CharField(max_length=100)
    result_count = models.IntegerField()
    timestamp = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.query} - {self.result_count} results"