from datetime import timedelta
from decimal import Decimal

from django.contrib.auth import get_user_model
from django.core.management.base import BaseCommand
from django.utils import timezone

from marketplace.demo_images import menu_item_thumb, restaurant_cover

from marketplace.models import (
    Address,
    CuisineType,
    CustomerProfile,
    DeliveryTask,
    Menu,
    MenuItem,
    MenuItemOption,
    MenuItemOptionGroup,
    MenuSection,
    Order,
    OrderItem,
    OrderStatusEvent,
    PaymentMethod,
    PaymentTransaction,
    PlatformConfig,
    PlatformRegion,
    Restaurant,
    RestaurantAddress,
    RestaurantConfig,
    RestaurantCoverageArea,
    RestaurantCuisineType,
    RestaurantOperatingHours,
    RestaurantPromotion,
    Role,
    ShoppingCart,
    SupportTicket,
)

User = get_user_model()

RESTAURANT_CATALOG = [
    {
        "name": "Spice Hub",
        "cuisine": "Indian",
        "description": "North Indian curries, tandoor breads, and aromatic biryanis.",
        "price": "$$",
        "min_order": "18.00",
        "email": "staff@spicehub.test",
        "sections": [
            {
                "name": "Curries",
                "items": [
                    {
                        "name": "Butter Chicken",
                        "description": "Tomato-cream curry with grilled chicken and basmati rice.",
                        "price": "16.50",
                        "extras": [("Extra naan", "2.50"), ("Mild spice", "0.00")],
                    },
                    {
                        "name": "Chana Masala",
                        "description": "Chickpeas in ginger-tomato masala with cumin rice.",
                        "price": "13.75",
                    },
                    {
                        "name": "Lamb Rogan Josh",
                        "description": "Slow-braised lamb with Kashmiri chiles and yogurt.",
                        "price": "19.25",
                    },
                ],
            },
            {
                "name": "Tandoor & Breads",
                "items": [
                    {
                        "name": "Garlic Naan",
                        "description": "Clay-oven flatbread with garlic butter.",
                        "price": "4.50",
                    },
                    {
                        "name": "Tandoori Chicken Plate",
                        "description": "Half chicken marinated in yogurt and spice blend.",
                        "price": "17.95",
                    },
                ],
            },
        ],
    },
    {
        "name": "Pasta Palace",
        "cuisine": "Italian",
        "description": "Fresh pasta, wood-fired pizza, and classic Roman plates.",
        "price": "$$$",
        "min_order": "22.00",
        "sections": [
            {
                "name": "Pasta",
                "items": [
                    {
                        "name": "Tagliatelle Bolognese",
                        "description": "Hand-cut pasta with slow-simmered beef and pork ragu.",
                        "price": "18.50",
                    },
                    {
                        "name": "Cacio e Pepe",
                        "description": "Pecorino Romano, black pepper, and silky tonnarelli.",
                        "price": "16.00",
                    },
                    {
                        "name": "Mushroom Ravioli",
                        "description": "Wild mushroom filling, sage brown butter, parmesan.",
                        "price": "19.75",
                    },
                ],
            },
            {
                "name": "Pizza",
                "items": [
                    {
                        "name": "Margherita DOC",
                        "description": "San Marzano tomatoes, bufala mozzarella, basil.",
                        "price": "17.25",
                        "extras": [("Add burrata", "4.00")],
                    },
                    {
                        "name": "Diavola",
                        "description": "Spicy salami, mozzarella, chili oil, oregano.",
                        "price": "18.95",
                    },
                ],
            },
        ],
    },
    {
        "name": "Sushi Zen",
        "cuisine": "Japanese",
        "description": "Omakase-quality nigiri, sashimi, and creative maki rolls.",
        "price": "$$$",
        "min_order": "25.00",
        "sections": [
            {
                "name": "Nigiri & Sashimi",
                "items": [
                    {
                        "name": "Chef's Nigiri Flight",
                        "description": "Eight pieces of seasonal fish over seasoned rice.",
                        "price": "28.00",
                    },
                    {
                        "name": "Salmon Sashimi",
                        "description": "Six slices of Norwegian salmon, wasabi, pickled ginger.",
                        "price": "14.50",
                    },
                ],
            },
            {
                "name": "Rolls",
                "items": [
                    {
                        "name": "Dragon Roll",
                        "description": "Eel, avocado, cucumber, unagi glaze.",
                        "price": "15.95",
                    },
                    {
                        "name": "Spicy Tuna Roll",
                        "description": "Bluefin tuna, chili mayo, sesame, scallion.",
                        "price": "13.50",
                    },
                    {
                        "name": "Veggie Rainbow Roll",
                        "description": "Avocado, cucumber, mango, assorted vegetables.",
                        "price": "12.25",
                    },
                ],
            },
        ],
    },
    {
        "name": "Taco Loco",
        "cuisine": "Mexican",
        "description": "Street-style tacos, birria, and fresh guacamole made to order.",
        "price": "$$",
        "min_order": "15.00",
        "sections": [
            {
                "name": "Tacos",
                "items": [
                    {
                        "name": "Al Pastor Tacos (3)",
                        "description": "Marinated pork, pineapple, cilantro, onion.",
                        "price": "12.95",
                    },
                    {
                        "name": "Carnitas Tacos (3)",
                        "description": "Crispy slow-cooked pork, salsa verde, lime.",
                        "price": "12.50",
                    },
                    {
                        "name": "Birria Quesadilla",
                        "description": "Stewed beef, Oaxaca cheese, consommé for dipping.",
                        "price": "14.75",
                    },
                ],
            },
            {
                "name": "Sides",
                "items": [
                    {
                        "name": "Guacamole & Chips",
                        "description": "Tableside-style guac with house-fried tortilla chips.",
                        "price": "8.50",
                    },
                ],
            },
        ],
    },
    {
        "name": "Bangkok Bites",
        "cuisine": "Thai",
        "description": "Bangkok street favorites — pad thai, curries, and mango sticky rice.",
        "price": "$$",
        "min_order": "16.00",
        "sections": [
            {
                "name": "Noodles & Rice",
                "items": [
                    {
                        "name": "Pad Thai",
                        "description": "Rice noodles, tamarind, peanuts, bean sprouts, lime.",
                        "price": "14.25",
                        "extras": [("Add shrimp", "4.00"), ("Extra peanuts", "1.00")],
                    },
                    {
                        "name": "Drunken Noodles",
                        "description": "Wide rice noodles, Thai basil, chili, soy.",
                        "price": "14.75",
                    },
                    {
                        "name": "Thai Fried Rice",
                        "description": "Jasmine rice, egg, peas, carrot, fish sauce.",
                        "price": "13.50",
                    },
                ],
            },
            {
                "name": "Curries",
                "items": [
                    {
                        "name": "Green Curry",
                        "description": "Coconut milk, bamboo shoots, Thai eggplant, basil.",
                        "price": "15.95",
                    },
                ],
            },
        ],
    },
    {
        "name": "Olympia Grill",
        "cuisine": "Mediterranean",
        "description": "Greek mezze, grilled seafood, and house-made pita.",
        "price": "$$$",
        "min_order": "20.00",
        "sections": [
            {
                "name": "Grill",
                "items": [
                    {
                        "name": "Chicken Souvlaki Plate",
                        "description": "Marinated skewers, lemon potatoes, tzatziki, pita.",
                        "price": "17.50",
                    },
                    {
                        "name": "Grilled Branzino",
                        "description": "Whole Mediterranean sea bass, herbs, olive oil.",
                        "price": "26.00",
                    },
                ],
            },
            {
                "name": "Mezze",
                "items": [
                    {
                        "name": "Mezze Sampler",
                        "description": "Hummus, baba ganoush, dolmas, feta, olives.",
                        "price": "15.25",
                    },
                    {
                        "name": "Greek Salad",
                        "description": "Tomatoes, cucumber, feta, oregano vinaigrette.",
                        "price": "11.50",
                    },
                ],
            },
        ],
    },
    {
        "name": "Seoul Street",
        "cuisine": "Korean",
        "description": "Korean BBQ bowls, kimchi fried rice, and crispy wings.",
        "price": "$$",
        "min_order": "17.00",
        "sections": [
            {
                "name": "Bowls",
                "items": [
                    {
                        "name": "Bulgogi Beef Bowl",
                        "description": "Sweet soy beef, sesame rice, pickled vegetables.",
                        "price": "15.95",
                    },
                    {
                        "name": "Bibimbap",
                        "description": "Mixed rice bowl, gochujang, fried egg, assorted banchan.",
                        "price": "14.50",
                    },
                ],
            },
            {
                "name": "Shareables",
                "items": [
                    {
                        "name": "Korean Fried Chicken",
                        "description": "Double-fried wings, gochujang glaze, pickles.",
                        "price": "16.75",
                    },
                    {
                        "name": "Kimchi Fried Rice",
                        "description": "Fermented kimchi, spam, scallions, fried egg.",
                        "price": "13.25",
                    },
                ],
            },
        ],
    },
    {
        "name": "Burger Boulevard",
        "cuisine": "American",
        "description": "Smash burgers, loaded fries, and thick shakes.",
        "price": "$$",
        "min_order": "14.00",
        "sections": [
            {
                "name": "Burgers",
                "items": [
                    {
                        "name": "Classic Smash Burger",
                        "description": "Two patties, American cheese, pickles, special sauce.",
                        "price": "13.95",
                        "extras": [("Bacon", "2.50"), ("Extra patty", "4.00")],
                    },
                    {
                        "name": "BBQ Bacon Burger",
                        "description": "Crispy bacon, cheddar, onion rings, smoky BBQ.",
                        "price": "15.50",
                    },
                    {
                        "name": "Mushroom Swiss",
                        "description": "Sautéed mushrooms, Swiss cheese, garlic aioli.",
                        "price": "14.75",
                    },
                ],
            },
            {
                "name": "Sides",
                "items": [
                    {
                        "name": "Truffle Parmesan Fries",
                        "description": "Crispy fries, truffle oil, parmesan, herbs.",
                        "price": "7.95",
                    },
                ],
            },
        ],
    },
    {
        "name": "Pho Saigon",
        "cuisine": "Vietnamese",
        "description": "Steam-rise pho, banh mi, and fresh spring rolls.",
        "price": "$$",
        "min_order": "16.00",
        "email": "staff@phosaigon.test",
        "sections": [
            {
                "name": "Pho",
                "items": [
                    {
                        "name": "Rare Beef Pho",
                        "description": "12-hour beef broth, rice noodles, Thai basil, lime.",
                        "price": "14.95",
                    },
                    {
                        "name": "Chicken Pho",
                        "description": "Poached chicken, star anise broth, bean sprouts.",
                        "price": "13.50",
                    },
                ],
            },
            {
                "name": "Sandwiches & Rolls",
                "items": [
                    {
                        "name": "Lemongrass Banh Mi",
                        "description": "Grilled pork, pickled daikon, cilantro, chili mayo.",
                        "price": "11.75",
                    },
                    {
                        "name": "Shrimp Summer Rolls (2)",
                        "description": "Rice paper, vermicelli, peanut dipping sauce.",
                        "price": "8.50",
                    },
                ],
            },
        ],
    },
    {
        "name": "Green Bowl Co.",
        "cuisine": "Mediterranean",
        "description": "Build-your-own grain bowls and cold-pressed juices.",
        "price": "$$",
        "min_order": "15.00",
        "email": "staff@greenbowl.test",
        "sections": [
            {
                "name": "Bowls",
                "items": [
                    {
                        "name": "Harissa Chicken Bowl",
                        "description": "Quinoa, charred chicken, cucumber, tahini.",
                        "price": "15.25",
                    },
                    {
                        "name": "Falafel Power Bowl",
                        "description": "Brown rice, falafel, hummus, roasted vegetables.",
                        "price": "13.95",
                    },
                ],
            },
            {
                "name": "Juices",
                "items": [
                    {
                        "name": "Green Glow Juice",
                        "description": "Kale, apple, ginger, lemon.",
                        "price": "7.50",
                    },
                ],
            },
        ],
    },
    {
        "name": "Cafe Crepe",
        "cuisine": "French",
        "description": "Sweet and savory buckwheat crepes, coffee, and brunch plates.",
        "price": "$$",
        "min_order": "12.00",
        "email": "staff@cafecrepe.test",
        "sections": [
            {
                "name": "Savory",
                "items": [
                    {
                        "name": "Ham & Gruyère Galette",
                        "description": "Buckwheat crepe, béchamel, ham, gruyère.",
                        "price": "14.25",
                    },
                    {
                        "name": "Mushroom & Goat Cheese",
                        "description": "Wild mushrooms, goat cheese, thyme.",
                        "price": "13.75",
                    },
                ],
            },
            {
                "name": "Sweet",
                "items": [
                    {
                        "name": "Nutella Banana Crepe",
                        "description": "Classic dessert crepe, powdered sugar.",
                        "price": "9.50",
                    },
                ],
            },
        ],
    },
    {
        "name": "Dim Sum Dynasty",
        "cuisine": "Chinese",
        "description": "Har gow, siu mai, and bamboo-steamed classics until midnight.",
        "price": "$$",
        "min_order": "18.00",
        "email": "staff@dimsum.test",
        "sections": [
            {
                "name": "Steamed",
                "items": [
                    {
                        "name": "Har Gow (4)",
                        "description": "Crystal shrimp dumplings, bamboo steamer.",
                        "price": "9.95",
                    },
                    {
                        "name": "Shumai (4)",
                        "description": "Pork and shrimp open-top dumplings.",
                        "price": "8.75",
                    },
                ],
            },
            {
                "name": "Noodles",
                "items": [
                    {
                        "name": "Beef Chow Fun",
                        "description": "Wide rice noodles, bean sprouts, scallions.",
                        "price": "14.50",
                    },
                ],
            },
        ],
    },
    {
        "name": "Curry Leaf",
        "cuisine": "Indian",
        "description": "South Indian dosas, uttapam, and filter coffee.",
        "price": "$$",
        "min_order": "16.00",
        "email": "staff@curryleaf.test",
        "sections": [
            {
                "name": "Dosas",
                "items": [
                    {
                        "name": "Masala Dosa",
                        "description": "Crispy crepe, spiced potato, coconut chutney.",
                        "price": "12.95",
                    },
                    {
                        "name": "Paneer Uttapam",
                        "description": "Thick rice pancake, cottage cheese, tomatoes.",
                        "price": "11.50",
                    },
                ],
            },
        ],
    },
    {
        "name": "Pizza Pronto",
        "cuisine": "Italian",
        "description": "Neapolitan pies in 12 minutes — perfect for late-night orders.",
        "price": "$$",
        "min_order": "19.00",
        "sections": [
            {
                "name": "Pizza",
                "items": [
                    {
                        "name": "Pepperoni Classico",
                        "description": "San Marzano sauce, mozzarella, cup-and-char pepperoni.",
                        "price": "16.50",
                    },
                    {
                        "name": "Quattro Formaggi",
                        "description": "Mozzarella, gorgonzola, fontina, parmesan.",
                        "price": "17.25",
                    },
                ],
            },
        ],
    },
]


def seed_demo_extras(users, restaurants_by_name):
    """Sample orders, promotions, payment methods, and support tickets."""
    customer_profile = users["customer_profile"]
    courier = users["courier"]
    support = users["support"]
    addr = users["customer_address"]
    now = timezone.now()

    PaymentMethod.objects.get_or_create(
        customer_profile=customer_profile,
        gateway_token="tok_demo_visa_4242",
        defaults={"method_type": "card", "last4": "4242", "expiry": "12/28"},
    )
    PaymentMethod.objects.get_or_create(
        customer_profile=customer_profile,
        gateway_token="tok_demo_mastercard_5454",
        defaults={"method_type": "card", "last4": "5454", "expiry": "06/27"},
    )

    spice = restaurants_by_name.get("Spice Hub")
    pasta = restaurants_by_name.get("Pasta Palace")
    promo_targets = [
        (spice, Decimal("10")),
        (pasta, Decimal("15")),
        (restaurants_by_name.get("Taco Loco"), Decimal("12")),
        (restaurants_by_name.get("Burger Boulevard"), Decimal("8")),
        (restaurants_by_name.get("Pizza Pronto"), Decimal("20")),
    ]
    for restaurant, pct in promo_targets:
        if not restaurant:
            continue
        RestaurantPromotion.objects.update_or_create(
            restaurant=restaurant,
            discount_type="percent",
            defaults={
                "discount_value": pct,
                "valid_from": now - timedelta(days=2),
                "valid_to": now + timedelta(days=60),
                "is_active": True,
            },
        )

    profile2_user, _ = User.objects.get_or_create(
        username="morgan@demo.test",
        defaults={
            "email": "morgan@demo.test",
            "user_type": "customer",
            "name": "Morgan Rivera",
        },
    )
    profile2_user.set_password("CustomerPass123!")
    profile2_user.save()
    profile2, _ = CustomerProfile.objects.get_or_create(
        user=profile2_user, defaults={"full_name": "Morgan Rivera"}
    )
    ShoppingCart.objects.get_or_create(customer_profile=profile2)
    addr2, _ = Address.objects.get_or_create(
        customer_profile=profile2,
        street="450 Valencia St",
        city="San Francisco",
        defaults={
            "postal_code": "94103",
            "label": "Loft",
            "latitude": Decimal("37.7648"),
            "longitude": Decimal("-122.4219"),
            "is_default": True,
        },
    )
    profile2.default_address = addr2
    profile2.save(update_fields=["default_address"])

    def create_sample_order(
        restaurant, status, total, item_name, item_price, with_delivery=False, profile=None, address=None
    ):
        order_profile = profile or customer_profile
        order_address = address or addr
        marker = f"seed-demo-{restaurant.id}-{status}-{order_profile.id}"
        if Order.objects.filter(order_level_instructions=marker).exists():
            return Order.objects.get(order_level_instructions=marker)
        menu_item = (
            MenuItem.objects.filter(
                menu_section__menu__restaurant=restaurant, name=item_name
            ).first()
        )
        payment = PaymentTransaction.objects.create(
            amount=Decimal(total),
            status=PaymentTransaction.STATUS_CAPTURED
            if status == Order.STATUS_DELIVERED
            else PaymentTransaction.STATUS_AUTHORIZED,
            gateway_transaction_id=f"gw_{marker}",
        )
        order = Order.objects.create(
            customer_profile=order_profile,
            restaurant=restaurant,
            delivery_address=order_address,
            payment_transaction=payment,
            status=status,
            subtotal_amount=Decimal(item_price),
            tax_amount=Decimal("2.15"),
            service_charge_amount=Decimal("1.25"),
            delivery_fee_amount=Decimal("3.99"),
            total_amount=Decimal(total),
            order_level_instructions=marker,
            confirmed_at=now - timedelta(hours=2),
        )
        OrderItem.objects.create(
            order=order,
            menu_item=menu_item,
            menu_item_name=item_name,
            menu_item_description=menu_item.description if menu_item else "",
            unit_price=Decimal(item_price),
            quantity=1,
        )
        OrderStatusEvent.objects.create(
            order=order,
            from_status=Order.STATUS_PENDING,
            to_status=status,
            source="seed_demo",
        )
        if with_delivery and status in (Order.STATUS_OUT, Order.STATUS_DELIVERED):
            task, _ = DeliveryTask.objects.get_or_create(
                order=order,
                defaults={
                    "restaurant": restaurant,
                    "courier_user": courier,
                    "status": "delivered" if status == Order.STATUS_DELIVERED else "en_route_customer",
                    "pickup_address": "200 Kitchen Ave, San Francisco",
                    "dropoff_address": "100 Market St, San Francisco",
                },
            )
            if status == Order.STATUS_DELIVERED:
                task.status = "delivered"
                task.save(update_fields=["status"])
        return order

    if spice:
        create_sample_order(
            spice, Order.STATUS_DELIVERED, "27.89", "Butter Chicken", "16.50", with_delivery=True
        )
        create_sample_order(spice, Order.STATUS_IN_PREPARATION, "24.40", "Chana Masala", "13.75")
    if pasta:
        create_sample_order(pasta, Order.STATUS_CONFIRMED, "26.15", "Margherita DOC", "17.25")
    sushi = restaurants_by_name.get("Sushi Zen")
    taco = restaurants_by_name.get("Taco Loco")
    if sushi:
        create_sample_order(sushi, Order.STATUS_OUT, "32.40", "Dragon Roll", "15.95", with_delivery=True)
    if taco:
        create_sample_order(taco, Order.STATUS_PENDING, "21.85", "Al Pastor Tacos (3)", "12.95")
    green_bowl = restaurants_by_name.get("Green Bowl Co.")
    if green_bowl:
        create_sample_order(
            green_bowl,
            Order.STATUS_DELIVERED,
            "22.10",
            "Harissa Chicken Bowl",
            "15.25",
            with_delivery=True,
            profile=profile2,
            address=addr2,
        )

    SupportTicket.objects.get_or_create(
        customer_profile=customer_profile,
        description="Demo: sauce was missing from sealed bag on last order.",
        defaults={
            "category": "order_quality",
            "priority": "normal",
            "status": "open",
            "assigned_agent": support,
        },
    )


def seed_menu_for_restaurant(restaurant, catalog_entry):
    Menu.objects.filter(restaurant=restaurant).delete()
    menu = Menu.objects.create(restaurant=restaurant, is_active=True)
    for order, section_data in enumerate(catalog_entry["sections"], start=1):
        section = MenuSection.objects.create(
            menu=menu, name=section_data["name"], display_order=order
        )
        for item_data in section_data["items"]:
            item = MenuItem.objects.create(
                menu_section=section,
                name=item_data["name"],
                description=item_data["description"],
                base_price=Decimal(item_data["price"]),
                image_url=menu_item_thumb(restaurant.name, item_data["name"]),
            )
            extras = item_data.get("extras")
            if extras:
                grp = MenuItemOptionGroup.objects.create(
                    menu_item=item,
                    name="Extras",
                    selection_type="multiple",
                    max_selections=len(extras),
                )
                for name, delta in extras:
                    MenuItemOption.objects.create(
                        option_group=grp, name=name, price_delta=Decimal(delta)
                    )


class Command(BaseCommand):
    help = "Seed demo restaurants, menus, and users"

    def handle(self, *args, **options):
        admin, _ = User.objects.get_or_create(
            username="admin@marketplace.test",
            defaults={
                "email": "admin@marketplace.test",
                "user_type": "admin",
                "name": "Platform Admin",
                "is_staff": True,
                "is_superuser": True,
            },
        )
        if not admin.has_usable_password():
            admin.set_password("AdminPass123!")
            admin.save()

        staff, _ = User.objects.get_or_create(
            username="staff@spicehub.test",
            defaults={
                "email": "staff@spicehub.test",
                "user_type": "restaurant_staff",
                "name": "Spice Hub Staff",
            },
        )
        staff.set_password("StaffPass123!")
        staff.save()

        courier, _ = User.objects.get_or_create(
            username="courier@marketplace.test",
            defaults={"email": "courier@marketplace.test", "user_type": "courier", "name": "Alex Courier"},
        )
        courier.set_password("CourierPass123!")
        courier.save()

        support, _ = User.objects.get_or_create(
            username="support@marketplace.test",
            defaults={
                "email": "support@marketplace.test",
                "user_type": "support",
                "name": "Sam Support",
            },
        )
        support.set_password("SupportPass123!")
        support.save()

        customer, _ = User.objects.get_or_create(
            username="customer@demo.test",
            defaults={"email": "customer@demo.test", "user_type": "customer", "name": "Jamie Customer"},
        )
        customer.set_password("CustomerPass123!")
        customer.save()
        profile, _ = CustomerProfile.objects.get_or_create(
            user=customer,
            defaults={
                "full_name": "Jamie Customer",
                "communication_preferences": '{"marketplace_plus": true}',
            },
        )
        profile.communication_preferences = '{"marketplace_plus": true}'
        ShoppingCart.objects.get_or_create(customer_profile=profile)
        addr, _ = Address.objects.get_or_create(
            customer_profile=profile,
            street="100 Market St",
            city="San Francisco",
            defaults={
                "postal_code": "94105",
                "label": "Home",
                "latitude": Decimal("37.7936"),
                "longitude": Decimal("-122.3960"),
                "is_default": True,
            },
        )
        profile.default_address = addr
        profile.save()
        Address.objects.get_or_create(
            customer_profile=profile,
            street="88 Van Ness Ave",
            city="San Francisco",
            defaults={
                "postal_code": "94102",
                "label": "Work",
                "latitude": Decimal("37.7749"),
                "longitude": Decimal("-122.4194"),
                "is_default": False,
            },
        )

        cuisine_names = {e["cuisine"] for e in RESTAURANT_CATALOG}
        for name in sorted(cuisine_names):
            CuisineType.objects.get_or_create(name=name)

        region, _ = PlatformRegion.objects.get_or_create(id=1, defaults={"coverage_definition": "{}"})
        PlatformConfig.objects.get_or_create(
            config_type="global_fees",
            defaults={"value": '{"tax_rate": 0.0825, "default_delivery_base": 2.99}', "version": 1},
        )
        plus_cfg, _ = PlatformConfig.objects.get_or_create(
            config_type="marketplace_plus",
            defaults={"value": '{"discount_percent": 15, "label": "Marketplace+"}', "version": 1},
        )
        plus_cfg.value = '{"discount_percent": 15, "label": "Marketplace+"}'
        plus_cfg.save(update_fields=["value"])

        restaurants_by_name = {}
        for entry in RESTAURANT_CATALOG:
            rname = entry["name"]
            cover = restaurant_cover(rname)
            email = entry.get("email") or f"contact@{rname.lower().replace(' ', '')}.test"
            restaurant, created = Restaurant.objects.get_or_create(
                name=rname,
                defaults={
                    "description": entry["description"],
                    "contact_email": email,
                    "contact_phone": "+1-555-0100",
                    "price_range": entry["price"],
                    "approval_status": "approved",
                    "platform_region": region,
                    "image_url": cover,
                },
            )
            restaurant.description = entry["description"]
            restaurant.price_range = entry["price"]
            restaurant.approval_status = "approved"
            restaurant.image_url = cover
            restaurant.is_active = True
            restaurant.save()

            cuisine = CuisineType.objects.get(name=entry["cuisine"])
            RestaurantCuisineType.objects.get_or_create(restaurant=restaurant, cuisine_type=cuisine)

            cfg, _ = RestaurantConfig.objects.get_or_create(restaurant=restaurant)
            cfg.minimum_order_value = Decimal(entry["min_order"])
            cfg.save()

            if not RestaurantCoverageArea.objects.filter(restaurant=restaurant).exists():
                RestaurantCoverageArea.objects.create(restaurant=restaurant, radius_km=Decimal("12"))

            if not RestaurantOperatingHours.objects.filter(restaurant=restaurant).exists():
                for day in (
                    "monday",
                    "tuesday",
                    "wednesday",
                    "thursday",
                    "friday",
                    "saturday",
                    "sunday",
                ):
                    RestaurantOperatingHours.objects.create(
                        restaurant=restaurant, day_of_week=day, open="10:00", close="22:00"
                    )

            if created and not RestaurantAddress.objects.filter(restaurant=restaurant).exists():
                rest_addr = Address.objects.create(
                    street="200 Kitchen Ave",
                    city="San Francisco",
                    postal_code="94105",
                    latitude=Decimal("37.7849"),
                    longitude=Decimal("-122.4094"),
                )
                RestaurantAddress.objects.create(restaurant=restaurant, address=rest_addr)

            seed_menu_for_restaurant(restaurant, entry)
            restaurants_by_name[rname] = restaurant

        seed_demo_extras(
            {
                "customer_profile": profile,
                "customer_address": addr,
                "courier": courier,
                "support": support,
            },
            restaurants_by_name,
        )

        Role.objects.get_or_create(description="customer")
        Role.objects.get_or_create(description="restaurant_staff")
        Role.objects.get_or_create(description="courier")
        Role.objects.get_or_create(description="admin")
        Role.objects.get_or_create(description="support")
        self._backfill_image_urls()
        self.stdout.write(
            self.style.SUCCESS(
                f"Demo data seeded: {len(RESTAURANT_CATALOG)} restaurants with full menus"
            )
        )

    def _backfill_image_urls(self):
        from marketplace.models.menus import MenuItem

        def needs_photo_refresh(stored: str, fresh: str) -> bool:
            stored = (stored or "").strip()
            if not stored:
                return True
            if stored.startswith("/api/demo-media/") or "demo-media" in stored:
                return True
            # Replace removed / broken Unsplash ids from earlier seeds.
            broken_ids = (
                "photo-1567620905732",
                "photo-1574484288502",
                "photo-1596040033227",
                "photo-1546069901",
                "photo-1565958011703",
                "photo-1550544925",
                "photo-1529042410499",
                "photo-1476224200721",
                "photo-1571091718767",
                "photo-1608030918037",
                "photo-1598860151177",
                "photo-1586495777744",
                "photo-1610057099431",
                "photo-1606755962773",
            )
            if any(bid in stored for bid in broken_ids):
                return True
            return stored != fresh

        for restaurant in Restaurant.objects.all():
            cover = restaurant_cover(restaurant.name)
            if needs_photo_refresh(restaurant.image_url, cover):
                restaurant.image_url = cover
                restaurant.save(update_fields=["image_url"])

        items = MenuItem.objects.select_related("menu_section__menu__restaurant")
        for item in items.iterator():
            rname = item.menu_section.menu.restaurant.name
            thumb = menu_item_thumb(rname, item.name)
            if needs_photo_refresh(item.image_url, thumb):
                item.image_url = thumb
                item.save(update_fields=["image_url"])
