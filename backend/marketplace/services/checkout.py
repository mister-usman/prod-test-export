import json
import math
import uuid
from decimal import Decimal
from datetime import datetime, timedelta

from django.db import transaction
from django.utils import timezone

from marketplace.models import (
    DeliveryTask,
    MenuItem,
    Notification,
    Order,
    OrderAuditEvent,
    OrderItem,
    OrderItemOption,
    OrderInstruction,
    OrderStatusEvent,
    PaymentMethod,
    PaymentTransaction,
    PlatformConfig,
    Restaurant,
    RestaurantConfig,
    ShoppingCart,
)


def _parse_preferences(profile):
    try:
        return json.loads(profile.communication_preferences or "{}")
    except json.JSONDecodeError:
        return {}


def is_marketplace_plus_subscriber(profile) -> bool:
    if not profile:
        return False
    return bool(_parse_preferences(profile).get("marketplace_plus"))


def marketplace_plus_discount_rate() -> Decimal:
    cfg = PlatformConfig.objects.filter(config_type="marketplace_plus").first()
    if cfg:
        try:
            data = json.loads(cfg.value or "{}")
            return Decimal(str(data.get("discount_percent", 15))) / Decimal("100")
        except (json.JSONDecodeError, TypeError):
            pass
    return Decimal("0.15")


def subscriber_discount_amount(subtotal: Decimal, profile) -> Decimal:
    if not is_marketplace_plus_subscriber(profile):
        return Decimal("0")
    amount = (subtotal * marketplace_plus_discount_rate()).quantize(Decimal("0.01"))
    return min(amount, subtotal)


def haversine_km(lat1, lon1, lat2, lon2):
    if None in (lat1, lon1, lat2, lon2):
        return 0.0
    r = 6371
    p1, p2 = math.radians(float(lat1)), math.radians(float(lat2))
    dphi = math.radians(float(lat2) - float(lat1))
    dlmb = math.radians(float(lon2) - float(lon1))
    a = math.sin(dphi / 2) ** 2 + math.cos(p1) * math.cos(p2) * math.sin(dlmb / 2) ** 2
    return 2 * r * math.asin(math.sqrt(a))


def get_active_restaurant_config(restaurant):
    return (
        RestaurantConfig.objects.filter(restaurant=restaurant, effective_to__isnull=True)
        .order_by("-effective_from")
        .first()
    )


def restaurant_is_open(restaurant, at=None):
    at = at or timezone.now()
    if restaurant.special_closures.filter(closure__date=at.date(), is_full_day=True).exists():
        return False
    weekday = at.strftime("%A").lower()
    hours = restaurant.operating_hours.filter(day_of_week__iexact=weekday, is_closed=False)
    if not hours.exists():
        return True
    current = at.strftime("%H:%M")
    for h in hours:
        if h.open <= current <= h.close:
            return True
    return False


def delivery_in_coverage(restaurant, address):
    coverage = restaurant.coverage_areas.first()
    if not coverage:
        return True
    rest_addr = restaurant.restaurant_addresses.select_related("address").first()
    if not rest_addr or not rest_addr.address.latitude:
        return True
    if not address.latitude or not address.longitude:
        return True
    dist = haversine_km(
        rest_addr.address.latitude,
        rest_addr.address.longitude,
        address.latitude,
        address.longitude,
    )
    return dist <= float(coverage.radius_km)


def calculate_charges(restaurant, subtotal: Decimal, address, profile=None):
    discount = subscriber_discount_amount(subtotal, profile)
    taxable_subtotal = subtotal - discount
    cfg = get_active_restaurant_config(restaurant)
    service_rate = Decimal("0.05")
    delivery_base = Decimal("2.99")
    tax_rate = Decimal("0.08")
    if cfg:
        try:
            sc = json.loads(cfg.service_charge_config or "{}")
            service_rate = Decimal(str(sc.get("rate", 0.05)))
        except json.JSONDecodeError:
            pass
        try:
            df = json.loads(cfg.delivery_fee_config or "{}")
            delivery_base = Decimal(str(df.get("base", 2.99)))
        except json.JSONDecodeError:
            pass
    service = (taxable_subtotal * service_rate).quantize(Decimal("0.01"))
    tax = (taxable_subtotal * tax_rate).quantize(Decimal("0.01"))
    delivery = delivery_base
    coverage = restaurant.coverage_areas.first()
    if coverage and address.latitude:
        rest_addr = restaurant.restaurant_addresses.select_related("address").first()
        if rest_addr and rest_addr.address.latitude:
            dist = haversine_km(
                rest_addr.address.latitude,
                rest_addr.address.longitude,
                address.latitude,
                address.longitude,
            )
            delivery += Decimal(str(max(0, dist - 2))) * Decimal("0.50")
    delivery = delivery.quantize(Decimal("0.01"))
    return {
        "discount_amount": discount,
        "taxable_subtotal": taxable_subtotal,
        "tax_amount": tax,
        "service_charge_amount": service,
        "delivery_fee_amount": delivery,
        "total_amount": taxable_subtotal + tax + service + delivery,
        "marketplace_plus_applied": discount > 0,
        "marketplace_plus_percent": str((marketplace_plus_discount_rate() * 100).quantize(Decimal("0.01"))),
    }


def mock_authorize_payment(profile, amount: Decimal, payment_token: str):
    method = PaymentMethod.objects.filter(
        customer_profile=profile, gateway_token=payment_token
    ).first()
    if not method and payment_token == "decline":
        tx = PaymentTransaction.objects.create(
            payment_method=None,
            amount=amount,
            status=PaymentTransaction.STATUS_DECLINED,
            failure_reason="Card declined",
        )
        return tx, False
    if not method:
        method = PaymentMethod.objects.create(
            customer_profile=profile,
            gateway_token=payment_token or f"tok_{uuid.uuid4().hex[:12]}",
            last4="4242",
            expiry="12/99",
        )
    tx = PaymentTransaction.objects.create(
        payment_method=method,
        amount=amount,
        status=PaymentTransaction.STATUS_CAPTURED,
        gateway_transaction_id=f"gw_{uuid.uuid4().hex[:16]}",
        captured_at=timezone.now(),
    )
    return tx, True


@transaction.atomic
def checkout_cart(profile, delivery_address, payment_token, instructions="", scheduled=False):
    cart = ShoppingCart.objects.filter(customer_profile=profile).prefetch_related(
        "items__menu_item", "items__selected_options__menu_item_option"
    ).first()
    if not cart or not cart.restaurant_id or not cart.items.exists():
        raise ValueError("Cart is empty")

    restaurant = Restaurant.objects.get(pk=cart.restaurant_id)
    if restaurant.approval_status != "approved" or not restaurant.is_active:
        raise ValueError("Restaurant is not available for orders")
    if not restaurant_is_open(restaurant):
        raise ValueError("Restaurant is currently closed")
    if not delivery_in_coverage(restaurant, delivery_address):
        raise ValueError("Delivery address is outside restaurant coverage")

    subtotal = Decimal("0")
    for item in cart.items.all():
        if not item.menu_item.is_available:
            raise ValueError(f"{item.menu_item.name} is unavailable")
        subtotal += item.total_price

    cfg = get_active_restaurant_config(restaurant)
    min_order = cfg.minimum_order_value if cfg else Decimal("0")
    if subtotal < min_order:
        raise ValueError(f"Minimum order value is {min_order}")

    charges = calculate_charges(restaurant, subtotal, delivery_address, profile)
    total = charges["total_amount"]

    tx, ok = mock_authorize_payment(profile, total, payment_token)
    if not ok:
        raise ValueError(tx.failure_reason or "Payment declined")

    order = Order.objects.create(
        customer_profile=profile,
        restaurant=restaurant,
        delivery_address=delivery_address,
        payment_transaction=tx,
        fulfillment_type="delivery",
        status=Order.STATUS_CONFIRMED,
        confirmed_at=timezone.now(),
        scheduled=scheduled,
        subtotal_amount=subtotal,
        discount_amount=charges["discount_amount"],
        tax_amount=charges["tax_amount"],
        service_charge_amount=charges["service_charge_amount"],
        delivery_fee_amount=charges["delivery_fee_amount"],
        total_amount=total,
        order_level_instructions=instructions,
        response_deadline=timezone.now() + timedelta(minutes=15),
    )

    for item in cart.items.all():
        oi = OrderItem.objects.create(
            order=order,
            menu_item=item.menu_item,
            menu_item_name=item.menu_item.name,
            menu_item_description=item.menu_item.description,
            unit_price=item.menu_item.base_price,
            quantity=item.quantity,
            special_instructions=item.item_level_instructions,
        )
        for opt in item.selected_options.all():
            OrderItemOption.objects.create(
                order_item=oi,
                option_name=opt.menu_item_option.name,
                price_delta=opt.menu_item_option.price_delta,
            )

    if instructions:
        OrderInstruction.objects.create(order=order, level="order", text_value=instructions)

    OrderStatusEvent.objects.create(
        order=order,
        from_status="",
        to_status=Order.STATUS_CONFIRMED,
        source="checkout",
    )
    OrderAuditEvent.objects.create(
        order=order,
        actor_type="customer",
        event_type="order_created",
        details=f"Order total {total}",
    )

    dropoff = f"{delivery_address.street}, {delivery_address.city}"
    DeliveryTask.objects.create(
        order=order,
        restaurant=restaurant,
        status="pending_assignment",
        dropoff_address=dropoff,
        restaurant_contact_phone=restaurant.contact_phone,
        customer_contact_phone=profile.user.phone,
        delivery_eta=timezone.now() + timedelta(minutes=45),
    )

    Notification.objects.create(
        customer_profile=profile,
        order=order,
        channel="in_app",
        content_template=f"Order #{order.id} confirmed at {restaurant.name}",
    )

    cart.items.all().delete()
    cart.restaurant = None
    cart.save()
    return order


def recalculate_cart_item(item):
    base = item.menu_item.base_price
    opts = sum(o.menu_item_option.price_delta for o in item.selected_options.all())
    item.total_price = (base + opts) * item.quantity
    item.save(update_fields=["total_price"])
