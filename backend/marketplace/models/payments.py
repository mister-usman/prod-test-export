from django.db import models


class PaymentMethod(models.Model):
    customer_profile = models.ForeignKey(
        "CustomerProfile", on_delete=models.CASCADE, related_name="payment_methods"
    )
    method_type = models.CharField(max_length=32, default="card")
    gateway_token = models.CharField(max_length=255)
    last4 = models.CharField(max_length=4, blank=True)
    expiry = models.CharField(max_length=7, blank=True)

    class Meta:
        db_table = "payment_method"


class PaymentTransaction(models.Model):
    STATUS_AUTHORIZED = "authorized"
    STATUS_CAPTURED = "captured"
    STATUS_DECLINED = "declined"
    STATUS_FAILED = "failed"

    payment_method = models.ForeignKey(
        PaymentMethod,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="transactions",
    )
    amount = models.DecimalField(max_digits=10, decimal_places=2)
    status = models.CharField(max_length=32, default=STATUS_AUTHORIZED)
    gateway_transaction_id = models.CharField(max_length=128, blank=True)
    authorized_at = models.DateTimeField(auto_now_add=True)
    captured_at = models.DateTimeField(null=True, blank=True)
    failure_reason = models.CharField(max_length=255, blank=True)

    class Meta:
        db_table = "payment_transaction"


class Refund(models.Model):
    order = models.ForeignKey("Order", on_delete=models.CASCADE, related_name="refunds")
    payment_transaction = models.ForeignKey(
        PaymentTransaction, on_delete=models.PROTECT, related_name="refunds"
    )
    refund_policy = models.ForeignKey(
        "RefundPolicy", on_delete=models.SET_NULL, null=True, blank=True, related_name="refunds"
    )
    total_refunded_amount = models.DecimalField(max_digits=10, decimal_places=2)
    requested_at = models.DateTimeField(auto_now_add=True)
    processed_at = models.DateTimeField(null=True, blank=True)
    gateway_refund_id = models.CharField(max_length=128, blank=True)
    status = models.CharField(max_length=32, default="pending")

    class Meta:
        db_table = "refund"


class RefundLineItem(models.Model):
    refund = models.ForeignKey(Refund, on_delete=models.CASCADE, related_name="line_items")
    order_item = models.ForeignKey(
        "OrderItem", on_delete=models.SET_NULL, null=True, blank=True, related_name="refund_lines"
    )
    refunded_amount = models.DecimalField(max_digits=10, decimal_places=2)
    reason = models.TextField(blank=True)

    class Meta:
        db_table = "refund_line_item"
