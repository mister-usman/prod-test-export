from django.db import migrations, models


class Migration(migrations.Migration):

    dependencies = [
        ("marketplace", "0001_initial"),
    ]

    operations = [
        migrations.AddField(
            model_name="restaurant",
            name="image_url",
            field=models.URLField(blank=True, default="", max_length=512),
        ),
        migrations.AddField(
            model_name="menuitem",
            name="image_url",
            field=models.URLField(blank=True, default="", max_length=512),
        ),
    ]
