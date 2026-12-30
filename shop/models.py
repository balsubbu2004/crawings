from django.core.validators import MaxValueValidator, MinValueValidator
import uuid
from django.db import models

class Category(models.Model):
    name = models.CharField(max_length=60)
    note = models.CharField(max_length=60, blank=True)
    order = models.PositiveIntegerField(default=0)

    class Meta:
        ordering = ["order", "name"]
        verbose_name_plural = "categories"

    def __str__(self):
        return self.name

class Item(models.Model):
    category = models.ForeignKey(Category, on_delete=models.CASCADE, related_name="items")
    name = models.CharField(max_length=80)
    price = models.PositiveIntegerField(help_text="In rupees")
    available = models.BooleanField(default=True)
    order = models.PositiveIntegerField(default=0)

    class Meta:
        ordering = ["order", "id"]

    def __str__(self):
        return f"{self.category}: {self.name}"

class Order(models.Model):
    STATUS = [("new", "Waiting for advance"), ("paid", "Check payment"),
              ("confirmed", "Confirmed"), ("cancelled", "Cancelled")]
    token = models.UUIDField(default=uuid.uuid4, unique=True, editable=False)
    name = models.CharField(max_length=80)
    phone = models.CharField(max_length=10)
    date_needed = models.DateField()
    address = models.TextField(max_length=500)
    notes = models.TextField(max_length=500, blank=True)
    total = models.PositiveIntegerField()
    advance = models.PositiveIntegerField()
    utr = models.CharField("UPI reference", max_length=12, blank=True)
    reuse_warning = models.CharField("Reused reference warning", max_length=200, blank=True)
    status = models.CharField(max_length=10, choices=STATUS, default="new")
    created = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-created"]

    def __str__(self):
        return f"Order #{self.pk} ({self.name})"

class OrderLine(models.Model):
    order = models.ForeignKey(Order, on_delete=models.CASCADE, related_name="lines")
    label = models.CharField(max_length=160)
    price = models.PositiveIntegerField()
    quantity = models.PositiveIntegerField()

class PaymentSettings(models.Model):
    advance_percent = models.PositiveIntegerField("Minimum advance (%)", default=20,
        validators=[MinValueValidator(1), MaxValueValidator(100)])
    upi_id = models.CharField("UPI ID", max_length=80, blank=True)
    upi_name = models.CharField("Name shown to customers", max_length=60, default="CraWings")
    # Stored in the database because Render's free plan deletes uploaded files.
    qr_data = models.TextField(blank=True, editable=False)
    refund_policy = models.TextField("Cancellation and refund rule", max_length=500,
        default="Ask us about cancellations and refunds before you pay.")

    class Meta:
        verbose_name_plural = "payment settings"

    def __str__(self):
        return "Payment settings"

    @classmethod
    def load(cls):
        return cls.objects.get_or_create(pk=1)[0]
