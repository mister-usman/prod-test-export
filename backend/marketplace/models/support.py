from django.db import models


class SupportTicket(models.Model):
    customer_profile = models.ForeignKey(
        "CustomerProfile",
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="support_tickets",
    )
    order = models.ForeignKey(
        "Order", on_delete=models.SET_NULL, null=True, blank=True, related_name="support_tickets"
    )
    payment_transaction = models.ForeignKey(
        "PaymentTransaction",
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="support_tickets",
    )
    category = models.CharField(max_length=64)
    description = models.TextField()
    priority = models.CharField(max_length=32, default="normal")
    status = models.CharField(max_length=32, default="open")
    resolution_outcome = models.CharField(max_length=255, blank=True)
    assigned_agent = models.ForeignKey(
        "User",
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="assigned_tickets",
    )
    created_at = models.DateTimeField(auto_now_add=True)
    closed_at = models.DateTimeField(null=True, blank=True)

    class Meta:
        db_table = "support_ticket"


class SupportTicketNote(models.Model):
    support_ticket = models.ForeignKey(
        SupportTicket, on_delete=models.CASCADE, related_name="notes"
    )
    author_user = models.ForeignKey(
        "User", on_delete=models.SET_NULL, null=True, blank=True, related_name="ticket_notes"
    )
    note = models.TextField()
    is_internal = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = "support_ticket_note"


class NotificationTemplate(models.Model):
    channel = models.CharField(max_length=32)
    content = models.TextField()
    name = models.CharField(max_length=128)
    locale = models.CharField(max_length=16, default="en")

    class Meta:
        db_table = "notification_template"


class Notification(models.Model):
    customer_profile = models.ForeignKey(
        "CustomerProfile", on_delete=models.CASCADE, related_name="notifications"
    )
    order = models.ForeignKey(
        "Order", on_delete=models.CASCADE, null=True, blank=True, related_name="notifications"
    )
    notification_template = models.ForeignKey(
        NotificationTemplate, on_delete=models.SET_NULL, null=True, blank=True
    )
    channel = models.CharField(max_length=32, default="in_app")
    content_template = models.TextField()
    sent_at = models.DateTimeField(auto_now_add=True)
    status = models.CharField(max_length=32, default="sent")

    class Meta:
        db_table = "notification"


class ReportMetricAggregate(models.Model):
    restaurant = models.ForeignKey(
        "Restaurant", on_delete=models.CASCADE, null=True, blank=True, related_name="metrics"
    )
    platform_config = models.ForeignKey(
        "PlatformConfig", on_delete=models.SET_NULL, null=True, blank=True, related_name="metrics"
    )
    metric = models.CharField(max_length=64)
    metric_type = models.CharField(max_length=32)
    value = models.DecimalField(max_digits=18, decimal_places=4)
    aggregation_window = models.CharField(max_length=32)
    calculated_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = "report_metric_aggregate"
