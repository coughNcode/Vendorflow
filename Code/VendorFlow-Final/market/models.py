from django.db import models
from django.contrib.auth.models import User
from django.core.validators import MinValueValidator, MaxValueValidator
from decimal import Decimal


class Profile(models.Model):
    user = models.OneToOneField(User, on_delete=models.CASCADE, related_name="profile")
    role = models.CharField(
        max_length=12,
        choices=[(x, x.title()) for x in ("customer", "vendor", "delivery")],
        default="customer",
    )
    balance = models.DecimalField(max_digits=12, decimal_places=2, default=0)

    class Meta:
        constraints = [
            models.CheckConstraint(
                condition=models.Q(balance__gte=0), name="wallet_nonnegative"
            )
        ]


class Store(models.Model):
    owner = models.OneToOneField(User, on_delete=models.PROTECT, related_name="store")
    name = models.CharField(max_length=100)
    category = models.CharField(
        max_length=12, choices=[("grocery", "Grocery"), ("pharmacy", "Pharmacy")]
    )
    approved = models.BooleanField(default=False)
    latitude = models.FloatField(
        validators=[MinValueValidator(-90), MaxValueValidator(90)]
    )
    longitude = models.FloatField(
        validators=[MinValueValidator(-180), MaxValueValidator(180)]
    )
    reliability = models.FloatField(
        default=3, validators=[MinValueValidator(0), MaxValueValidator(5)]
    )

    def __str__(self):
        return self.name


class Product(models.Model):
    name = models.CharField(max_length=100, unique=True)
    category = models.CharField(
        max_length=12, choices=[("grocery", "Grocery"), ("pharmacy", "Pharmacy")]
    )
    unit = models.CharField(max_length=50, default="1 pack")
    icon = models.CharField(max_length=20, default="📦")
    prescription = models.BooleanField(default=False)

    def __str__(self):
        return self.name


class Stock(models.Model):
    store = models.ForeignKey(Store, on_delete=models.PROTECT, related_name="stock")
    product = models.ForeignKey(Product, on_delete=models.PROTECT)
    price = models.DecimalField(
        max_digits=10, decimal_places=2, validators=[MinValueValidator(Decimal("0.01"))]
    )
    quantity = models.PositiveIntegerField(default=0)

    class Meta:
        constraints = [
            models.UniqueConstraint(fields=["store", "product"], name="unique_listing"),
            models.CheckConstraint(
                condition=models.Q(price__gt=0), name="stock_positive_price"
            ),
        ]


class Order(models.Model):
    checkout_key = models.UUIDField(null=True, blank=True, unique=True, editable=False)
    STATES = [
        (x, x.replace("_", " ").title())
        for x in ("placed", "confirmed", "out_for_delivery", "delivered", "cancelled")
    ]
    customer = models.ForeignKey(User, on_delete=models.PROTECT, related_name="orders")
    store = models.ForeignKey(Store, on_delete=models.PROTECT, related_name="orders")
    courier = models.ForeignKey(
        User, on_delete=models.PROTECT, null=True, blank=True, related_name="deliveries"
    )
    status = models.CharField(max_length=24, choices=STATES, default="placed")
    total = models.DecimalField(max_digits=12, decimal_places=2)
    payment = models.CharField(max_length=10, default="cod")
    address = models.CharField(max_length=240)
    latitude = models.FloatField()
    longitude = models.FloatField()
    score = models.FloatField()
    distance = models.FloatField()
    candidates = models.JSONField(default=list)
    declined_stores = models.JSONField(default=list)
    declined_couriers = models.JSONField(default=list)
    courier_accepted = models.BooleanField(default=False)
    offer_expires = models.DateTimeField(null=True, blank=True, db_index=True)
    rx_status = models.CharField(max_length=12, default="not_required")
    rx_file = models.BinaryField(null=True, blank=True, editable=False)
    rx_type = models.CharField(max_length=40, blank=True)
    created = models.DateTimeField(auto_now_add=True)
    confirmed = models.DateTimeField(null=True, blank=True)
    delivered = models.DateTimeField(null=True, blank=True)

    class Meta:
        ordering = ["-created"]
        indexes = [
            models.Index(fields=["customer", "-created"], name="orders_customer_time"),
            models.Index(fields=["store", "-created"], name="orders_store_time"),
            models.Index(fields=["courier", "-created"], name="orders_courier_time"),
        ]
        constraints = [
            models.CheckConstraint(
                condition=models.Q(total__gt=0), name="order_positive_total"
            ),
            models.CheckConstraint(
                condition=models.Q(payment__in=["cod", "wallet"]),
                name="order_valid_payment",
            ),
            models.CheckConstraint(
                condition=~models.Q(status__in=["out_for_delivery", "delivered"])
                | models.Q(courier__isnull=False),
                name="delivery_has_courier",
            ),
        ]


class Line(models.Model):
    order = models.ForeignKey(Order, on_delete=models.CASCADE, related_name="lines")
    stock = models.ForeignKey(Stock, on_delete=models.PROTECT)
    quantity = models.PositiveIntegerField()
    price = models.DecimalField(max_digits=10, decimal_places=2)

    class Meta:
        constraints = [
            models.UniqueConstraint(
                fields=["order", "stock"], name="unique_order_line"
            ),
            models.CheckConstraint(
                condition=models.Q(quantity__gt=0, price__gt=0),
                name="line_positive_values",
            ),
        ]


class Event(models.Model):
    order = models.ForeignKey(
        Order, on_delete=models.CASCADE, related_name="events", null=True, blank=True
    )
    actor = models.ForeignKey(User, on_delete=models.SET_NULL, null=True)
    message = models.CharField(max_length=240)
    created = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-created"]


class Ledger(models.Model):
    request_key = models.UUIDField(null=True, blank=True, unique=True, editable=False)
    user = models.ForeignKey(User, on_delete=models.PROTECT, related_name="ledger")
    amount = models.DecimalField(max_digits=12, decimal_places=2)
    reason = models.CharField(max_length=100)
    order = models.ForeignKey(Order, on_delete=models.PROTECT, null=True, blank=True)
    created = models.DateTimeField(auto_now_add=True)


class Review(models.Model):
    order = models.OneToOneField(Order, on_delete=models.CASCADE)
    rating = models.PositiveSmallIntegerField(
        validators=[MinValueValidator(1), MaxValueValidator(5)]
    )
    comment = models.CharField(max_length=240, blank=True)

    class Meta:
        constraints = [
            models.CheckConstraint(
                condition=models.Q(rating__range=(1, 5)), name="valid_review_rating"
            )
        ]
