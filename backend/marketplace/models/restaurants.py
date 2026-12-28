from django.db import models


class PlatformRegion(models.Model):
    coverage_definition = models.TextField(blank=True, default="{}")

    class Meta:
        db_table = "platform_region"


class RefundPolicy(models.Model):
    scope = models.CharField(max_length=64)
    rules_definition = models.TextField(default="{}")

    class Meta:
        db_table = "refund_policy"


class Restaurant(models.Model):
    name = models.CharField(max_length=255)
    description = models.TextField(blank=True)
    contact_phone = models.CharField(max_length=32, blank=True)
    contact_email = models.EmailField(blank=True)
    price_range = models.CharField(max_length=16, blank=True)
    approval_status = models.CharField(max_length=32, default="pending")
    tax_region = models.CharField(max_length=64, blank=True)
    platform_region = models.ForeignKey(
        PlatformRegion,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="restaurants",
    )
    is_active = models.BooleanField(default=True)
    image_url = models.CharField(max_length=512, blank=True, default="")

    class Meta:
        db_table = "restaurant"


class RestaurantAddress(models.Model):
    restaurant = models.ForeignKey(
        Restaurant, on_delete=models.CASCADE, related_name="restaurant_addresses"
    )
    address = models.ForeignKey(
        "Address", on_delete=models.CASCADE, related_name="restaurant_links"
    )

    class Meta:
        db_table = "restaurant_address"


class CuisineType(models.Model):
    name = models.CharField(max_length=128, unique=True)

    class Meta:
        db_table = "cuisine_type"


class RestaurantCuisineType(models.Model):
    restaurant = models.ForeignKey(
        Restaurant, on_delete=models.CASCADE, related_name="cuisine_links"
    )
    cuisine_type = models.ForeignKey(
        CuisineType, on_delete=models.CASCADE, related_name="restaurant_links"
    )

    class Meta:
        db_table = "restaurant_cuisine_type"
        unique_together = ("restaurant", "cuisine_type")


class RestaurantCoverageArea(models.Model):
    restaurant = models.ForeignKey(
        Restaurant, on_delete=models.CASCADE, related_name="coverage_areas"
    )
    type = models.CharField(max_length=32, default="radius")
    polygon_coordinates = models.TextField(blank=True, default="[]")
    radius_km = models.DecimalField(max_digits=10, decimal_places=2, default=5)
    zone_name = models.CharField(max_length=128, blank=True)

    class Meta:
        db_table = "restaurant_coverage_area"


class TimeSlot(models.Model):
    restaurant = models.ForeignKey(
        Restaurant, on_delete=models.CASCADE, related_name="time_slots"
    )
    start = models.DateTimeField()
    end = models.DateTimeField()
    slot_type = models.CharField(max_length=32, default="delivery")
    capacity = models.IntegerField(default=10)

    class Meta:
        db_table = "time_slot"


class RestaurantOperatingHours(models.Model):
    restaurant = models.ForeignKey(
        Restaurant, on_delete=models.CASCADE, related_name="operating_hours"
    )
    time_slot = models.ForeignKey(
        TimeSlot, on_delete=models.SET_NULL, null=True, blank=True, related_name="operating_hours"
    )
    day_of_week = models.CharField(max_length=16)
    open = models.CharField(max_length=8)
    close = models.CharField(max_length=8)
    is_closed = models.BooleanField(default=False)

    class Meta:
        db_table = "restaurant_operating_hours"


class RestaurantSpecialClosure(models.Model):
    restaurant = models.ForeignKey(
        Restaurant, on_delete=models.CASCADE, related_name="special_closures"
    )
    closure = models.DateTimeField()
    reason = models.CharField(max_length=255, blank=True)
    is_full_day = models.BooleanField(default=True)

    class Meta:
        db_table = "restaurant_special_closure"


class RestaurantConfig(models.Model):
    restaurant = models.ForeignKey(
        Restaurant, on_delete=models.CASCADE, related_name="configs"
    )
    refund_policy = models.ForeignKey(
        RefundPolicy, on_delete=models.SET_NULL, null=True, blank=True, related_name="restaurant_configs"
    )
    minimum_order_value = models.DecimalField(max_digits=10, decimal_places=2, default=0)
    service_charge_config = models.TextField(blank=True, default='{"rate": 0.05}')
    delivery_fee_config = models.TextField(blank=True, default='{"base": 2.99}')
    effective_from = models.DateTimeField(auto_now_add=True)
    effective_to = models.DateTimeField(null=True, blank=True)

    class Meta:
        db_table = "restaurant_config"


class PlatformConfig(models.Model):
    refund_policy = models.ForeignKey(
        RefundPolicy, on_delete=models.SET_NULL, null=True, blank=True, related_name="platform_configs"
    )
    config_type = models.CharField(max_length=64)
    value = models.TextField(default="{}")
    version = models.IntegerField(default=1)

    class Meta:
        db_table = "platform_config"


class RestaurantOnboarding(models.Model):
    restaurant = models.ForeignKey(
        Restaurant, on_delete=models.CASCADE, related_name="onboarding_records"
    )
    approved_by_user = models.ForeignKey(
        "User", on_delete=models.SET_NULL, null=True, blank=True, related_name="approved_onboardings"
    )
    submitted_at = models.DateTimeField(auto_now_add=True)
    approved_at = models.DateTimeField(null=True, blank=True)

    class Meta:
        db_table = "restaurant_onboarding"


class RestaurantDocument(models.Model):
    restaurant_onboarding = models.ForeignKey(
        RestaurantOnboarding, on_delete=models.CASCADE, related_name="documents"
    )
    document_type = models.CharField(max_length=64)
    storage_url = models.URLField(max_length=512)
    uploaded_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = "restaurant_document"


class RestaurantPromotion(models.Model):
    restaurant = models.ForeignKey(
        Restaurant, on_delete=models.CASCADE, related_name="promotions"
    )
    discount_value = models.DecimalField(max_digits=10, decimal_places=2)
    discount_type = models.CharField(max_length=32, default="percent")
    valid_from = models.DateTimeField()
    valid_to = models.DateTimeField()
    is_active = models.BooleanField(default=True)

    class Meta:
        db_table = "restaurant_promotion"
