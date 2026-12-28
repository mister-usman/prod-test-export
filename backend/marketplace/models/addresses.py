from django.db import models


class Address(models.Model):
    customer_profile = models.ForeignKey(
        "CustomerProfile",
        on_delete=models.CASCADE,
        related_name="addresses",
        null=True,
        blank=True,
    )
    label = models.CharField(max_length=64, blank=True)
    street = models.CharField(max_length=255)
    city = models.CharField(max_length=128)
    postal_code = models.CharField(max_length=32)
    country = models.CharField(max_length=64, default="US")
    latitude = models.DecimalField(max_digits=10, decimal_places=6, null=True, blank=True)
    longitude = models.DecimalField(max_digits=10, decimal_places=6, null=True, blank=True)
    is_default = models.BooleanField(default=False)

    class Meta:
        db_table = "address"
