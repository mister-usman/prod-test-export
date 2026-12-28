from decimal import Decimal

from django.contrib.auth import authenticate
from django.db.models import Q
from rest_framework import serializers

from marketplace.models import (
    Address,
    CartItem,
    CartItemOption,
    CuisineType,
    CustomerProfile,
    DeliveryTask,
    Menu,
    MenuItem,
    MenuItemOption,
    MenuItemOptionGroup,
    MenuSection,
    Order,
    PlatformConfig,
    Restaurant,
    RestaurantConfig,
    RestaurantCoverageArea,
    RestaurantCuisineType,
    RestaurantOperatingHours,
    Role,
    ShoppingCart,
    SupportTicket,
    User,
    UserRole,
)
from marketplace.services.checkout import (
    calculate_charges,
    delivery_in_coverage,
    get_active_restaurant_config,
    recalculate_cart_item,
    restaurant_is_open,
)


class UserSerializer(serializers.ModelSerializer):
    class Meta:
        model = User
        fields = ("id", "username", "email", "name", "phone", "user_type", "status")


class RegisterSerializer(serializers.Serializer):
    email = serializers.EmailField()
    password = serializers.CharField(min_length=8, write_only=True)
    full_name = serializers.CharField()
    user_type = serializers.ChoiceField(
        choices=["customer", "restaurant_staff", "courier", "admin", "support"],
        default="customer",
    )

    def create(self, validated_data):
        email = validated_data["email"]
        user = User.objects.create_user(
            username=email,
            email=email,
            password=validated_data["password"],
            name=validated_data["full_name"],
            user_type=validated_data.get("user_type", "customer"),
        )
        if user.user_type == "customer":
            profile = CustomerProfile.objects.create(user=user, full_name=validated_data["full_name"])
            ShoppingCart.objects.create(customer_profile=profile)
        return user


class AddressSerializer(serializers.ModelSerializer):
    class Meta:
        model = Address
        fields = (
            "id",
            "label",
            "street",
            "city",
            "postal_code",
            "country",
            "latitude",
            "longitude",
            "is_default",
        )


class CuisineTypeSerializer(serializers.ModelSerializer):
    class Meta:
        model = CuisineType
        fields = ("id", "name")


class RestaurantOperatingHoursSerializer(serializers.ModelSerializer):
    class Meta:
        model = RestaurantOperatingHours
        fields = ("id", "day_of_week", "open", "close", "is_closed")


class RestaurantCoverageSerializer(serializers.ModelSerializer):
    class Meta:
        model = RestaurantCoverageArea
        fields = ("id", "type", "radius_km", "zone_name", "polygon_coordinates")


class RestaurantListSerializer(serializers.ModelSerializer):
    cuisines = serializers.SerializerMethodField()
    minimum_order_value = serializers.SerializerMethodField()
    is_open = serializers.SerializerMethodField()
    image_url = serializers.SerializerMethodField()

    class Meta:
        model = Restaurant
        fields = (
            "id",
            "name",
            "description",
            "contact_phone",
            "contact_email",
            "price_range",
            "approval_status",
            "cuisines",
            "minimum_order_value",
            "is_open",
            "image_url",
        )

    def get_cuisines(self, obj):
        return list(
            obj.cuisine_links.select_related("cuisine_type").values_list(
                "cuisine_type__name", flat=True
            )
        )

    def get_minimum_order_value(self, obj):
        cfg = get_active_restaurant_config(obj)
        return str(cfg.minimum_order_value) if cfg else "0.00"

    def get_is_open(self, obj):
        return restaurant_is_open(obj)

    def get_image_url(self, obj):
        from marketplace.image_urls import normalize_restaurant_image_url

        return normalize_restaurant_image_url(obj)


class RestaurantDetailSerializer(RestaurantListSerializer):
    operating_hours = RestaurantOperatingHoursSerializer(many=True, read_only=True)
    coverage_areas = RestaurantCoverageSerializer(many=True, read_only=True)
    promotions = serializers.SerializerMethodField()

    class Meta(RestaurantListSerializer.Meta):
        fields = RestaurantListSerializer.Meta.fields + (
            "operating_hours",
            "coverage_areas",
            "promotions",
        )

    def get_promotions(self, obj):
        from django.utils import timezone

        now = timezone.now()
        promos = obj.promotions.filter(is_active=True, valid_from__lte=now, valid_to__gte=now)
        return [
            {
                "id": p.id,
                "discount_type": p.discount_type,
                "discount_value": str(p.discount_value),
            }
            for p in promos
        ]


class RestaurantWriteSerializer(serializers.ModelSerializer):
    cuisine_ids = serializers.ListField(child=serializers.IntegerField(), required=False)

    class Meta:
        model = Restaurant
        fields = (
            "id",
            "name",
            "description",
            "contact_phone",
            "contact_email",
            "price_range",
            "approval_status",
            "tax_region",
            "is_active",
            "image_url",
            "cuisine_ids",
        )

    def update(self, instance, validated_data):
        cuisine_ids = validated_data.pop("cuisine_ids", None)
        for k, v in validated_data.items():
            setattr(instance, k, v)
        instance.save()
        if cuisine_ids is not None:
            RestaurantCuisineType.objects.filter(restaurant=instance).delete()
            for cid in cuisine_ids:
                RestaurantCuisineType.objects.create(restaurant=instance, cuisine_type_id=cid)
        return instance

    def create(self, validated_data):
        cuisine_ids = validated_data.pop("cuisine_ids", [])
        restaurant = Restaurant.objects.create(**validated_data)
        for cid in cuisine_ids:
            RestaurantCuisineType.objects.create(restaurant=restaurant, cuisine_type_id=cid)
        RestaurantConfig.objects.create(restaurant=restaurant, minimum_order_value=Decimal("15.00"))
        RestaurantCoverageArea.objects.create(restaurant=restaurant, radius_km=Decimal("8"))
        return restaurant


class MenuItemOptionSerializer(serializers.ModelSerializer):
    class Meta:
        model = MenuItemOption
        fields = ("id", "name", "price_delta")


class MenuItemOptionGroupSerializer(serializers.ModelSerializer):
    options = MenuItemOptionSerializer(many=True, read_only=True)

    class Meta:
        model = MenuItemOptionGroup
        fields = ("id", "name", "selection_type", "min_selections", "max_selections", "options")


class MenuItemSerializer(serializers.ModelSerializer):
    option_groups = MenuItemOptionGroupSerializer(many=True, read_only=True)
    image_url = serializers.SerializerMethodField()

    class Meta:
        model = MenuItem
        fields = (
            "id",
            "name",
            "description",
            "base_price",
            "is_available",
            "image_url",
            "option_groups",
        )

    def get_image_url(self, obj):
        from marketplace.image_urls import normalize_menu_item_image_url

        return normalize_menu_item_image_url(obj)


class MenuSectionSerializer(serializers.ModelSerializer):
    items = MenuItemSerializer(many=True, read_only=True)

    class Meta:
        model = MenuSection
        fields = ("id", "name", "display_order", "items")


class MenuSerializer(serializers.ModelSerializer):
    sections = MenuSectionSerializer(many=True, read_only=True)
    restaurant_name = serializers.CharField(source="restaurant.name", read_only=True)

    class Meta:
        model = Menu
        fields = ("id", "restaurant", "restaurant_name", "is_active", "service_types", "sections")


class CartItemSerializer(serializers.ModelSerializer):
    menu_item_name = serializers.CharField(source="menu_item.name", read_only=True)
    image_url = serializers.SerializerMethodField()
    option_ids = serializers.ListField(child=serializers.IntegerField(), write_only=True, required=False)

    class Meta:
        model = CartItem
        fields = (
            "id",
            "menu_item",
            "menu_item_name",
            "image_url",
            "quantity",
            "total_price",
            "item_level_instructions",
            "option_ids",
        )
        read_only_fields = ("total_price",)

    def get_image_url(self, obj):
        from marketplace.image_urls import normalize_menu_item_image_url

        return normalize_menu_item_image_url(obj.menu_item)


class CartSerializer(serializers.ModelSerializer):
    items = CartItemSerializer(many=True, read_only=True)
    restaurant_name = serializers.CharField(source="restaurant.name", read_only=True)
    pricing_preview = serializers.SerializerMethodField()

    class Meta:
        model = ShoppingCart
        fields = ("id", "restaurant", "restaurant_name", "items", "pricing_preview", "updated_at")

    def get_pricing_preview(self, obj):
        if not obj.restaurant_id:
            return None
        subtotal = sum(i.total_price for i in obj.items.all())
        addr = None
        request = self.context.get("request")
        if request and request.user.is_authenticated:
            profile = getattr(request.user, "customer_profile", None)
            if profile and profile.default_address_id:
                addr = profile.default_address
        if not addr:
            return {"subtotal": str(subtotal)}
        profile = getattr(request.user, "customer_profile", None) if request else None
        charges = calculate_charges(obj.restaurant, subtotal, addr, profile)
        payload = {"subtotal": str(subtotal)}
        for key, value in charges.items():
            if isinstance(value, bool):
                payload[key] = value
            else:
                payload[key] = str(value)
        return payload


class OrderSerializer(serializers.ModelSerializer):
    restaurant_name = serializers.CharField(source="restaurant.name", read_only=True)
    items = serializers.SerializerMethodField()

    class Meta:
        model = Order
        fields = (
            "id",
            "restaurant",
            "restaurant_name",
            "status",
            "fulfillment_type",
            "subtotal_amount",
            "discount_amount",
            "tax_amount",
            "service_charge_amount",
            "delivery_fee_amount",
            "total_amount",
            "confirmed_at",
            "created_at",
            "order_level_instructions",
            "items",
        )

    def get_items(self, obj):
        return [
            {
                "name": i.menu_item_name,
                "quantity": i.quantity,
                "unit_price": str(i.unit_price),
            }
            for i in obj.items.all()
        ]


class CheckoutSerializer(serializers.Serializer):
    delivery_address_id = serializers.IntegerField()
    payment_token = serializers.CharField(default="tok_visa")
    instructions = serializers.CharField(required=False, allow_blank=True)
    scheduled = serializers.BooleanField(default=False)


class DeliveryTaskSerializer(serializers.ModelSerializer):
    order_summary = serializers.SerializerMethodField()

    class Meta:
        model = DeliveryTask
        fields = (
            "id",
            "order",
            "restaurant",
            "courier_user",
            "status",
            "pickup_eta",
            "delivery_eta",
            "pickup_address",
            "dropoff_address",
            "order_summary",
        )

    def get_order_summary(self, obj):
        return OrderSerializer(obj.order).data


class SupportTicketSerializer(serializers.ModelSerializer):
    class Meta:
        model = SupportTicket
        fields = (
            "id",
            "category",
            "description",
            "priority",
            "status",
            "order",
            "payment_transaction",
            "resolution_outcome",
            "created_at",
            "closed_at",
        )
        read_only_fields = ("status", "resolution_outcome", "closed_at")


class PlatformConfigSerializer(serializers.ModelSerializer):
    class Meta:
        model = PlatformConfig
        fields = ("id", "config_type", "value", "version")


class RoleSerializer(serializers.ModelSerializer):
    class Meta:
        model = Role
        fields = ("id", "description")


class MenuItemWriteSerializer(serializers.ModelSerializer):
    class Meta:
        model = MenuItem
        fields = (
            "id",
            "menu_section",
            "name",
            "description",
            "base_price",
            "is_available",
            "image_url",
        )


class MenuSectionWriteSerializer(serializers.ModelSerializer):
    class Meta:
        model = MenuSection
        fields = ("id", "menu", "name", "display_order")
