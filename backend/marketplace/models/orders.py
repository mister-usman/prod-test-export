from django.db import models


class Order(models.Model):
    STATUS_PENDING = "pending"
    STATUS_CONFIRMED = "confirmed"
    STATUS_IN_PREPARATION = "in_preparation"
    STATUS_READY = "ready_for_pickup"
    STATUS_OUT = "out_for_delivery"
    STATUS_DELIVERED = "delivered"
    STATUS_CANCELLED = "cancelled"

    customer_profile = models.ForeignKey(
        "CustomerProfile", on_delete=models.PROTECT, related_name="orders"
    )
    restaurant = models.ForeignKey(
        "Restaurant", on_delete=models.PROTECT, related_name="orders"
    )
    delivery_address = models.ForeignKey(
        "Address", on_delete=models.PROTECT, related_name="orders"
    )
    payment_transaction = models.ForeignKey(
        "PaymentTransaction",
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="orders",
    )
    fulfillment_type = models.CharField(max_length=32, default="delivery")
    status = models.CharField(max_length=32, default=STATUS_PENDING)
    confirmed_at = models.DateTimeField(null=True, blank=True)
    scheduled = models.BooleanField(default=False)
    subtotal_amount = models.DecimalField(max_digits=10, decimal_places=2)
    discount_amount = models.DecimalField(max_digits=10, decimal_places=2, default=0)
    tax_amount = models.DecimalField(max_digits=10, decimal_places=2, default=0)
    service_charge_amount = models.DecimalField(max_digits=10, decimal_places=2, default=0)
    delivery_fee_amount = models.DecimalField(max_digits=10, decimal_places=2, default=0)
    total_amount = models.DecimalField(max_digits=10, decimal_places=2)
    cancellation_status = models.CharField(max_length=32, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    order_level_instructions = models.TextField(blank=True)
    response_deadline = models.DateTimeField(null=True, blank=True)

    class Meta:
        db_table = "order"
        ordering = ["-created_at"]


class OrderItem(models.Model):
    order = models.ForeignKey(Order, on_delete=models.CASCADE, related_name="items")
    menu_item = models.ForeignKey(
        "MenuItem", on_delete=models.SET_NULL, null=True, blank=True, related_name="order_items"
    )
    menu_item_name = models.CharField(max_length=255)
    menu_item_description = models.TextField(blank=True)
    unit_price = models.DecimalField(max_digits=10, decimal_places=2)
    quantity = models.PositiveIntegerField()
    special_instructions = models.TextField(blank=True)

    class Meta:
        db_table = "order_item"


class OrderItemOption(models.Model):
    order_item = models.ForeignKey(
        OrderItem, on_delete=models.CASCADE, related_name="options"
    )
    option_name = models.CharField(max_length=128)
    price_delta = models.DecimalField(max_digits=10, decimal_places=2, default=0)

    class Meta:
        db_table = "order_item_option"


class OrderInstruction(models.Model):
    order = models.ForeignKey(Order, on_delete=models.CASCADE, related_name="instructions")
    level = models.CharField(max_length=32)
    text_value = models.TextField()

    class Meta:
        db_table = "order_instruction"


class OrderStatusEvent(models.Model):
    order = models.ForeignKey(Order, on_delete=models.CASCADE, related_name="status_events")
    changed_by_user = models.ForeignKey(
        "User", on_delete=models.SET_NULL, null=True, blank=True, related_name="order_status_changes"
    )
    from_status = models.CharField(max_length=32)
    to_status = models.CharField(max_length=32)
    changed_at = models.DateTimeField(auto_now_add=True)
    source = models.CharField(max_length=64, default="system")

    class Meta:
        db_table = "order_status_event"


class OrderAuditEvent(models.Model):
    order = models.ForeignKey(Order, on_delete=models.CASCADE, related_name="audit_events")
    actor_user = models.ForeignKey(
        "User", on_delete=models.SET_NULL, null=True, blank=True, related_name="order_audit_actions"
    )
    actor_type = models.CharField(max_length=32)
    event_type = models.CharField(max_length=64)
    details = models.TextField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = "order_audit_event"


class OrderPromotion(models.Model):
    order = models.ForeignKey(Order, on_delete=models.CASCADE, related_name="promotions")
    restaurant_promotion = models.ForeignKey(
        "RestaurantPromotion", on_delete=models.SET_NULL, null=True, blank=True
    )
    discount_amount = models.DecimalField(max_digits=10, decimal_places=2)

    class Meta:
        db_table = "order_promotion"


class OrderTimeSlot(models.Model):
    order = models.OneToOneField(Order, on_delete=models.CASCADE, related_name="time_slot_booking")
    time_slot = models.ForeignKey(
        "TimeSlot", on_delete=models.SET_NULL, null=True, blank=True, related_name="order_bookings"
    )

    class Meta:
        db_table = "order_time_slot"
