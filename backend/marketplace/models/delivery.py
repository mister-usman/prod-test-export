from django.db import models


class DeliveryTask(models.Model):
    order = models.OneToOneField(
        "Order", on_delete=models.CASCADE, related_name="delivery_task"
    )
    restaurant = models.ForeignKey(
        "Restaurant", on_delete=models.CASCADE, related_name="delivery_tasks"
    )
    courier_user = models.ForeignKey(
        "User",
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="delivery_tasks",
    )
    time_slot = models.ForeignKey(
        "TimeSlot", on_delete=models.SET_NULL, null=True, blank=True, related_name="delivery_tasks"
    )
    status = models.CharField(max_length=48, default="pending_assignment")
    pickup_eta = models.DateTimeField(null=True, blank=True)
    delivery_eta = models.DateTimeField(null=True, blank=True)
    pickup_address = models.CharField(max_length=512, blank=True)
    dropoff_address = models.CharField(max_length=512, blank=True)
    restaurant_contact_phone = models.CharField(max_length=32, blank=True)
    customer_contact_phone = models.CharField(max_length=32, blank=True)

    class Meta:
        db_table = "delivery_task"


class DeliveryTaskStatusEvent(models.Model):
    delivery_task = models.ForeignKey(
        DeliveryTask, on_delete=models.CASCADE, related_name="status_events"
    )
    user = models.ForeignKey(
        "User", on_delete=models.SET_NULL, null=True, blank=True, related_name="delivery_status_updates"
    )
    from_status = models.CharField(max_length=48)
    to_status = models.CharField(max_length=48)
    changed_at = models.DateTimeField(auto_now_add=True)
    source = models.CharField(max_length=64, default="courier")

    class Meta:
        db_table = "delivery_task_status_event"


class ProofOfDelivery(models.Model):
    delivery_task = models.OneToOneField(
        DeliveryTask, on_delete=models.CASCADE, related_name="proof_of_delivery"
    )
    completed_at = models.DateTimeField(auto_now_add=True)
    notes = models.TextField(blank=True)
    confirmation_code = models.CharField(max_length=64, blank=True)
    latitude = models.DecimalField(max_digits=10, decimal_places=6, null=True, blank=True)
    longitude = models.DecimalField(max_digits=10, decimal_places=6, null=True, blank=True)

    class Meta:
        db_table = "proof_of_delivery"


class PodPhoto(models.Model):
    proof_of_delivery = models.ForeignKey(
        ProofOfDelivery, on_delete=models.CASCADE, related_name="photos"
    )
    photo_url = models.URLField(max_length=512)
    captured_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = "pod_photo"


class MappingServiceRequest(models.Model):
    order = models.ForeignKey(
        "Order", on_delete=models.CASCADE, null=True, blank=True, related_name="mapping_requests"
    )
    delivery_task = models.ForeignKey(
        DeliveryTask, on_delete=models.CASCADE, null=True, blank=True, related_name="mapping_requests"
    )
    request_type = models.CharField(max_length=64)
    request_payload = models.TextField(blank=True, default="{}")
    response_payload = models.TextField(blank=True, default="{}")
    requested_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = "mapping_service_request"
