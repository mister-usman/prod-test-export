from django.db import migrations, models


class Migration(migrations.Migration):
    dependencies = [
        ("marketplace", "0002_restaurant_menuitem_image_url"),
    ]

    operations = [
        migrations.AlterField(
            model_name="restaurant",
            name="image_url",
            field=models.CharField(blank=True, default="", max_length=512),
        ),
        migrations.AlterField(
            model_name="menuitem",
            name="image_url",
            field=models.CharField(blank=True, default="", max_length=512),
        ),
    ]