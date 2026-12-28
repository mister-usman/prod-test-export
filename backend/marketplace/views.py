import json
from decimal import Decimal

from django.contrib.auth import authenticate
from django.db.models import Count, Q, Sum
from django.utils import timezone
from rest_framework import status, viewsets
from rest_framework.decorators import action, api_view, permission_classes
from rest_framework.permissions import AllowAny, IsAuthenticated
from rest_framework.response import Response
from rest_framework_simplejwt.tokens import RefreshToken

from marketplace.models import (
    Address,
    CartItem,
    CartItemOption,
    CuisineType,
    CustomerProfile,
    DeliveryTask,
    DeliveryTaskStatusEvent,
    Menu,
    MenuItem,
    MenuSection,
    Order,
    OrderAuditEvent,
    OrderStatusEvent,
    PlatformConfig,
    ProofOfDelivery,
    Restaurant,
    Role,
    ShoppingCart,
    SupportTicket,
    User,
    UserRole,
)
from marketplace.permissions import IsAdmin, IsCourier, IsRestaurantStaff, IsSupportAgent
from marketplace.serializers import (
    AddressSerializer,
    CartItemSerializer,
    CartSerializer,
    CheckoutSerializer,
    CuisineTypeSerializer,
    DeliveryTaskSerializer,
    MenuItemSerializer,
    MenuItemWriteSerializer,
    MenuSectionWriteSerializer,
    MenuSerializer,
    OrderSerializer,
    PlatformConfigSerializer,
    RegisterSerializer,
    RestaurantDetailSerializer,
    RestaurantListSerializer,
    RestaurantWriteSerializer,
    RoleSerializer,
    SupportTicketSerializer,
    UserSerializer,
)
from marketplace.services.checkout import (
    checkout_cart,
    is_marketplace_plus_subscriber,
    marketplace_plus_discount_rate,
    recalculate_cart_item,
)


@api_view(["GET"])
@permission_classes([AllowAny])
def health(request):
    return Response({"status": "ok"})


@api_view(["GET"])
@permission_classes([AllowAny])
def health_ready(request):
    from django.db import connection

    try:
        connection.ensure_connection()
        with connection.cursor() as cursor:
            cursor.execute("SELECT 1")
    except Exception:
        return Response({"status": "unavailable"}, status=status.HTTP_503_SERVICE_UNAVAILABLE)
    return Response({"status": "ok"})


@api_view(["POST"])
@permission_classes([AllowAny])
def register(request):
    ser = RegisterSerializer(data=request.data)
    ser.is_valid(raise_exception=True)
    user = ser.save()
    refresh = RefreshToken.for_user(user)
    return Response(
        {
            "user": UserSerializer(user).data,
            "access": str(refresh.access_token),
            "refresh": str(refresh),
        },
        status=status.HTTP_201_CREATED,
    )


@api_view(["POST"])
@permission_classes([AllowAny])
def login(request):
    email = request.data.get("email") or request.data.get("username")
    password = request.data.get("password")
    user = authenticate(username=email, password=password)
    if not user:
        return Response({"detail": "Invalid credentials"}, status=status.HTTP_401_UNAUTHORIZED)
    if user.status == "deactivated":
        return Response({"detail": "Account deactivated"}, status=status.HTTP_403_FORBIDDEN)
    refresh = RefreshToken.for_user(user)
    return Response(
        {"user": UserSerializer(user).data, "access": str(refresh.access_token), "refresh": str(refresh)}
    )


@api_view(["GET"])
@permission_classes([IsAuthenticated])
def me(request):
    data = UserSerializer(request.user).data
    if hasattr(request.user, "customer_profile"):
        profile = request.user.customer_profile
        plus = is_marketplace_plus_subscriber(profile)
        data["profile"] = {
            "id": profile.id,
            "full_name": profile.full_name,
            "addresses": AddressSerializer(profile.addresses.all(), many=True).data,
            "marketplace_plus": plus,
            "marketplace_plus_discount_percent": str(
                (marketplace_plus_discount_rate() * 100).quantize(Decimal("0.01"))
            ),
        }
    return Response(data)


@api_view(["PATCH"])
@permission_classes([IsAuthenticated])
def profile_preferences(request):
    if request.user.user_type != "customer" or not hasattr(request.user, "customer_profile"):
        return Response({"detail": "Customer profile required"}, status=status.HTTP_400_BAD_REQUEST)
    profile = request.user.customer_profile
    prefs = {}
    try:
        prefs = json.loads(profile.communication_preferences or "{}")
    except json.JSONDecodeError:
        pass
    if "marketplace_plus" in request.data:
        prefs["marketplace_plus"] = bool(request.data["marketplace_plus"])
    profile.communication_preferences = json.dumps(prefs)
    profile.save(update_fields=["communication_preferences"])
    plus = is_marketplace_plus_subscriber(profile)
    return Response(
        {
            "marketplace_plus": plus,
            "marketplace_plus_discount_percent": str(
                (marketplace_plus_discount_rate() * 100).quantize(Decimal("0.01"))
            ),
        }
    )


@api_view(["GET"])
@permission_classes([AllowAny])
def catalog_hero(request):
    from marketplace.image_urls import normalize_catalog_hero_url

    return Response({"image_url": normalize_catalog_hero_url()})


@api_view(["GET"])
@permission_classes([AllowAny])
def search(request):
    q = request.query_params.get("q", "").strip()
    restaurants = Restaurant.objects.filter(approval_status="approved", is_active=True)
    if q:
        restaurants = restaurants.filter(
            Q(name__icontains=q)
            | Q(description__icontains=q)
            | Q(cuisine_links__cuisine_type__name__icontains=q)
        ).distinct()
    cuisine = request.query_params.get("cuisine")
    if cuisine:
        restaurants = restaurants.filter(cuisine_links__cuisine_type__name__iexact=cuisine)
    items = MenuItem.objects.filter(
        is_available=True, menu_section__menu__restaurant__approval_status="approved"
    ).select_related("menu_section__menu__restaurant")
    if q:
        items = items.filter(Q(name__icontains=q) | Q(description__icontains=q))
    return Response(
        {
            "restaurants": RestaurantListSerializer(restaurants[:20], many=True).data,
            "menu_items": MenuItemSerializer(items[:30], many=True).data,
        }
    )


@api_view(["GET"])
@permission_classes([IsAuthenticated])
def report_summary(request):
    qs = Order.objects.all()
    if request.user.user_type == "restaurant_staff":
        qs = qs.filter(restaurant__contact_email=request.user.email)
    agg = qs.aggregate(
        orders=Count("id"),
        revenue=Sum("total_amount"),
        cancelled=Count("id", filter=Q(status=Order.STATUS_CANCELLED)),
    )
    return Response(
        {
            "order_count": agg["orders"] or 0,
            "gross_revenue": str(agg["revenue"] or 0),
            "cancellations": agg["cancelled"] or 0,
        }
    )


def _get_profile(user):
    profile, _ = CustomerProfile.objects.get_or_create(
        user=user, defaults={"full_name": user.name or user.username}
    )
    cart, _ = ShoppingCart.objects.get_or_create(customer_profile=profile)
    return profile, cart


class RestaurantViewSet(viewsets.ModelViewSet):
    queryset = Restaurant.objects.all().prefetch_related("cuisine_links__cuisine_type")
    permission_classes = [AllowAny]

    def get_serializer_class(self):
        if self.action == "retrieve":
            return RestaurantDetailSerializer
        if self.action in ("create", "update", "partial_update"):
            return RestaurantWriteSerializer
        return RestaurantListSerializer

    def get_permissions(self):
        if self.action in ("create", "destroy", "approve"):
            return [IsAdmin()]
        if self.action in ("update", "partial_update"):
            if self.request.user.is_authenticated and self.request.user.user_type in (
                "admin",
                "restaurant_staff",
            ):
                return [IsAuthenticated()]
            return [IsAdmin()]
        return [AllowAny()]

    def get_queryset(self):
        qs = super().get_queryset()
        if self.action == "list":
            show_all = (
                self.request.user.is_authenticated
                and self.request.user.user_type == "admin"
                and self.request.query_params.get("all") == "1"
            )
            if not show_all:
                qs = qs.filter(approval_status="approved", is_active=True)
            cuisine = self.request.query_params.get("cuisine")
            if cuisine:
                qs = qs.filter(cuisine_links__cuisine_type__name__iexact=cuisine)
            sort = self.request.query_params.get("sort")
            if sort == "name":
                qs = qs.order_by("name")
        return qs

    @action(detail=True, methods=["post"], permission_classes=[IsAdmin])
    def approve(self, request, pk=None):
        restaurant = self.get_object()
        restaurant.approval_status = "approved"
        restaurant.save(update_fields=["approval_status"])
        return Response(RestaurantDetailSerializer(restaurant).data)

    @action(detail=True, methods=["get"])
    def menu(self, request, pk=None):
        restaurant = self.get_object()
        menu = (
            Menu.objects.filter(restaurant=restaurant, is_active=True)
            .prefetch_related(
                "sections__items__option_groups__options",
                "sections__items__menu_section__menu__restaurant",
            )
            .first()
        )
        if not menu:
            return Response({"detail": "No menu"}, status=404)
        return Response(MenuSerializer(menu).data)


class CuisineTypeViewSet(viewsets.ReadOnlyModelViewSet):
    queryset = CuisineType.objects.all()
    serializer_class = CuisineTypeSerializer
    permission_classes = [AllowAny]


class MenuViewSet(viewsets.ModelViewSet):
    queryset = Menu.objects.filter(is_active=True).prefetch_related(
        "sections__items__option_groups__options",
        "sections__items__menu_section__menu__restaurant",
    )
    serializer_class = MenuSerializer

    def get_permissions(self):
        if self.action in ("list", "retrieve"):
            return [AllowAny()]
        return [IsAuthenticated()]


class MenuItemViewSet(viewsets.ModelViewSet):
    queryset = MenuItem.objects.all().prefetch_related("option_groups__options")

    def get_serializer_class(self):
        if self.action in ("create", "update", "partial_update"):
            return MenuItemWriteSerializer
        return MenuItemSerializer

    def get_permissions(self):
        if self.request.method in ("GET", "HEAD", "OPTIONS"):
            return [AllowAny()]
        if (
            self.request.user.is_authenticated
            and self.request.user.user_type in ("restaurant_staff", "admin")
        ):
            return [IsAuthenticated()]
        return [IsAdmin()]

    @action(detail=True, methods=["post"])
    def set_availability(self, request, pk=None):
        item = self.get_object()
        item.is_available = bool(request.data.get("is_available", True))
        item.save(update_fields=["is_available"])
        return Response(MenuItemSerializer(item).data)


class CartViewSet(viewsets.ViewSet):
    permission_classes = [IsAuthenticated]

    def list(self, request):
        _, cart = _get_profile(request.user)
        return Response(CartSerializer(cart, context={"request": request}).data)

    @action(detail=False, methods=["post"])
    def add_item(self, request):
        profile, cart = _get_profile(request.user)
        menu_item = MenuItem.objects.select_related("menu_section__menu").get(
            pk=request.data["menu_item_id"]
        )
        restaurant = menu_item.menu_section.menu.restaurant
        if cart.restaurant_id and cart.restaurant_id != restaurant.id:
            return Response(
                {"detail": "Cart is restricted to one restaurant"},
                status=status.HTTP_400_BAD_REQUEST,
            )
        cart.restaurant = restaurant
        cart.save()
        item, created = CartItem.objects.get_or_create(
            shopping_cart=cart,
            menu_item=menu_item,
            defaults={"quantity": int(request.data.get("quantity", 1))},
        )
        if not created:
            item.quantity += int(request.data.get("quantity", 1))
        item.item_level_instructions = request.data.get("instructions", "")
        item.save()
        for oid in request.data.get("option_ids", []):
            CartItemOption.objects.get_or_create(cart_item=item, menu_item_option_id=oid)
        recalculate_cart_item(item)
        return Response(CartSerializer(cart, context={"request": request}).data)

    @action(detail=False, methods=["post"])
    def update_item(self, request):
        _, cart = _get_profile(request.user)
        item = CartItem.objects.get(pk=request.data["item_id"], shopping_cart=cart)
        if "quantity" in request.data:
            item.quantity = max(1, int(request.data["quantity"]))
        item.save()
        recalculate_cart_item(item)
        return Response(CartSerializer(cart, context={"request": request}).data)

    @action(detail=False, methods=["post"])
    def remove_item(self, request):
        _, cart = _get_profile(request.user)
        CartItem.objects.filter(pk=request.data["item_id"], shopping_cart=cart).delete()
        if not cart.items.exists():
            cart.restaurant = None
            cart.save()
        return Response(CartSerializer(cart, context={"request": request}).data)

    @action(detail=False, methods=["post"])
    def checkout(self, request):
        profile, _ = _get_profile(request.user)
        ser = CheckoutSerializer(data=request.data)
        ser.is_valid(raise_exception=True)
        try:
            address = profile.addresses.get(pk=ser.validated_data["delivery_address_id"])
        except Address.DoesNotExist:
            return Response({"detail": "Address not found"}, status=404)
        try:
            order = checkout_cart(
                profile,
                address,
                ser.validated_data["payment_token"],
                ser.validated_data.get("instructions", ""),
                ser.validated_data.get("scheduled", False),
            )
        except ValueError as e:
            return Response({"detail": str(e)}, status=400)
        return Response(OrderSerializer(order).data, status=201)


class OrderViewSet(viewsets.ReadOnlyModelViewSet):
    serializer_class = OrderSerializer
    permission_classes = [IsAuthenticated]

    def get_queryset(self):
        user = self.request.user
        if user.user_type == "customer" and hasattr(user, "customer_profile"):
            return Order.objects.filter(customer_profile=user.customer_profile)
        if user.user_type == "restaurant_staff":
            return Order.objects.filter(restaurant__contact_email=user.email)
        if user.user_type == "courier":
            return Order.objects.filter(delivery_task__courier_user=user)
        if user.user_type in ("admin", "support"):
            return Order.objects.all()
        return Order.objects.none()

    @action(detail=True, methods=["post"])
    def update_status(self, request, pk=None):
        order = self.get_object()
        new_status = request.data.get("status")
        allowed = {
            Order.STATUS_PENDING: [Order.STATUS_CONFIRMED, Order.STATUS_CANCELLED],
            Order.STATUS_CONFIRMED: [Order.STATUS_IN_PREPARATION, Order.STATUS_CANCELLED],
            Order.STATUS_IN_PREPARATION: [Order.STATUS_READY, Order.STATUS_CANCELLED],
            Order.STATUS_READY: [Order.STATUS_OUT, Order.STATUS_CANCELLED],
            Order.STATUS_OUT: [Order.STATUS_DELIVERED],
        }
        if new_status not in allowed.get(order.status, []):
            return Response({"detail": "Invalid status transition"}, status=400)
        old = order.status
        order.status = new_status
        order.save(update_fields=["status"])
        OrderStatusEvent.objects.create(
            order=order,
            changed_by_user=request.user,
            from_status=old,
            to_status=new_status,
            source="api",
        )
        return Response(OrderSerializer(order).data)

    @action(detail=True, methods=["post"])
    def cancel(self, request, pk=None):
        order = self.get_object()
        if order.status in (Order.STATUS_DELIVERED, Order.STATUS_CANCELLED):
            return Response({"detail": "Cannot cancel"}, status=400)
        order.status = Order.STATUS_CANCELLED
        order.cancellation_status = "cancelled_by_customer"
        order.save(update_fields=["status", "cancellation_status"])
        OrderAuditEvent.objects.create(
            order=order,
            actor_user=request.user,
            actor_type=request.user.user_type,
            event_type="cancellation",
            details=request.data.get("reason", ""),
        )
        return Response(OrderSerializer(order).data)


class AddressViewSet(viewsets.ModelViewSet):
    serializer_class = AddressSerializer
    permission_classes = [IsAuthenticated]

    def get_queryset(self):
        if hasattr(self.request.user, "customer_profile"):
            return self.request.user.customer_profile.addresses.all()
        return Address.objects.none()

    def perform_create(self, serializer):
        profile, _ = _get_profile(self.request.user)
        addr = serializer.save(customer_profile=profile)
        if serializer.validated_data.get("is_default") or not profile.default_address_id:
            profile.default_address = addr
            profile.save(update_fields=["default_address"])


class DeliveryTaskViewSet(viewsets.ModelViewSet):
    serializer_class = DeliveryTaskSerializer
    permission_classes = [IsAuthenticated]
    queryset = DeliveryTask.objects.select_related("order", "restaurant")

    def get_queryset(self):
        user = self.request.user
        if user.user_type == "courier":
            return self.queryset.filter(courier_user=user)
        if user.user_type == "restaurant_staff":
            return self.queryset.filter(restaurant__contact_email=user.email)
        if user.user_type in ("admin", "support"):
            return self.queryset
        return DeliveryTask.objects.none()

    @action(detail=True, methods=["post"])
    def assign_courier(self, request, pk=None):
        task = self.get_object()
        courier_id = request.data.get("courier_user_id")
        task.courier_user_id = courier_id or request.user.id
        task.status = "assigned"
        task.save()
        return Response(DeliveryTaskSerializer(task).data)

    @action(detail=True, methods=["post"])
    def update_status(self, request, pk=None):
        task = self.get_object()
        new_status = request.data["status"]
        old = task.status
        task.status = new_status
        task.save(update_fields=["status"])
        DeliveryTaskStatusEvent.objects.create(
            delivery_task=task,
            user=request.user,
            from_status=old,
            to_status=new_status,
        )
        if new_status == "delivered":
            task.order.status = Order.STATUS_DELIVERED
            task.order.save(update_fields=["status"])
            ProofOfDelivery.objects.get_or_create(
                delivery_task=task,
                defaults={
                    "notes": request.data.get("notes", ""),
                    "confirmation_code": request.data.get("confirmation_code", ""),
                },
            )
        return Response(DeliveryTaskSerializer(task).data)


class SupportTicketViewSet(viewsets.ModelViewSet):
    serializer_class = SupportTicketSerializer
    permission_classes = [IsAuthenticated]

    def get_queryset(self):
        user = self.request.user
        if user.user_type in ("admin", "support"):
            return SupportTicket.objects.all()
        if hasattr(user, "customer_profile"):
            return SupportTicket.objects.filter(customer_profile=user.customer_profile)
        return SupportTicket.objects.none()

    def perform_create(self, serializer):
        profile = getattr(self.request.user, "customer_profile", None)
        serializer.save(customer_profile=profile, status="open")


class PlatformConfigViewSet(viewsets.ModelViewSet):
    queryset = PlatformConfig.objects.all()
    serializer_class = PlatformConfigSerializer
    permission_classes = [IsAdmin]


class UserAdminViewSet(viewsets.ReadOnlyModelViewSet):
    queryset = User.objects.all()
    serializer_class = UserSerializer
    permission_classes = [IsAdmin]


class RoleViewSet(viewsets.ModelViewSet):
    queryset = Role.objects.all()
    serializer_class = RoleSerializer
    permission_classes = [IsAdmin]

    @action(detail=True, methods=["post"])
    def assign_user(self, request, pk=None):
        role = self.get_object()
        user = User.objects.get(pk=request.data["user_id"])
        UserRole.objects.get_or_create(user=user, role=role)
        return Response({"detail": "assigned"})
