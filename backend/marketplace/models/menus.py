from django.db import models


class Menu(models.Model):
    restaurant = models.ForeignKey(
        "Restaurant", on_delete=models.CASCADE, related_name="menus"
    )
    is_active = models.BooleanField(default=True)
    service_types = models.CharField(max_length=64, default="delivery,pickup")
    valid_from = models.DateTimeField(auto_now_add=True)
    valid_to = models.DateTimeField(null=True, blank=True)

    class Meta:
        db_table = "menu"


class MenuSection(models.Model):
    menu = models.ForeignKey(Menu, on_delete=models.CASCADE, related_name="sections")
    display_order = models.IntegerField(default=0)
    name = models.CharField(max_length=128)

    class Meta:
        db_table = "menu_section"
        ordering = ["display_order", "id"]


class MenuItem(models.Model):
    menu_section = models.ForeignKey(
        MenuSection, on_delete=models.CASCADE, related_name="items"
    )
    base_price = models.DecimalField(max_digits=10, decimal_places=2)
    is_available = models.BooleanField(default=True)
    name = models.CharField(max_length=255)
    description = models.TextField(blank=True)
    image_url = models.CharField(max_length=512, blank=True, default="")

    class Meta:
        db_table = "menu_item"


class MenuItemOptionGroup(models.Model):
    menu_item = models.ForeignKey(
        MenuItem, on_delete=models.CASCADE, related_name="option_groups"
    )
    name = models.CharField(max_length=128)
    selection_type = models.CharField(max_length=32, default="single")
    min_selections = models.IntegerField(default=0)
    max_selections = models.IntegerField(default=1)

    class Meta:
        db_table = "menu_item_option_group"


class MenuItemOption(models.Model):
    option_group = models.ForeignKey(
        MenuItemOptionGroup, on_delete=models.CASCADE, related_name="options"
    )
    name = models.CharField(max_length=128)
    price_delta = models.DecimalField(max_digits=10, decimal_places=2, default=0)

    class Meta:
        db_table = "menu_item_option"


class MenuVersion(models.Model):
    restaurant = models.ForeignKey(
        "Restaurant", on_delete=models.CASCADE, related_name="menu_versions"
    )
    menu = models.ForeignKey(Menu, on_delete=models.CASCADE, related_name="versions")
    created_by_user = models.ForeignKey(
        "User", on_delete=models.SET_NULL, null=True, blank=True, related_name="menu_versions_created"
    )
    version = models.CharField(max_length=32)
    snapshot_data = models.TextField(default="{}")
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = "menu_version"


class ShoppingCart(models.Model):
    customer_profile = models.OneToOneField(
        "CustomerProfile", on_delete=models.CASCADE, related_name="shopping_cart"
    )
    restaurant = models.ForeignKey(
        "Restaurant", on_delete=models.SET_NULL, null=True, blank=True, related_name="carts"
    )
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        db_table = "shopping_cart"


class CartItem(models.Model):
    shopping_cart = models.ForeignKey(
        ShoppingCart, on_delete=models.CASCADE, related_name="items"
    )
    menu_item = models.ForeignKey(MenuItem, on_delete=models.CASCADE, related_name="cart_items")
    quantity = models.PositiveIntegerField(default=1)
    total_price = models.DecimalField(max_digits=10, decimal_places=2, default=0)
    item_level_instructions = models.TextField(blank=True)

    class Meta:
        db_table = "cart_item"


class CartItemOption(models.Model):
    cart_item = models.ForeignKey(
        CartItem, on_delete=models.CASCADE, related_name="selected_options"
    )
    menu_item_option = models.ForeignKey(
        MenuItemOption, on_delete=models.CASCADE, related_name="cart_selections"
    )

    class Meta:
        db_table = "cart_item_option"
