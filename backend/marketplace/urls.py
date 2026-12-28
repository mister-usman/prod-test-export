from django.urls import include, path
from rest_framework.routers import DefaultRouter

from marketplace import views
from marketplace.demo_media import serve_demo_media

router = DefaultRouter()
router.register(r"restaurants", views.RestaurantViewSet, basename="restaurant")
router.register(r"cuisines", views.CuisineTypeViewSet, basename="cuisine")
router.register(r"menus", views.MenuViewSet, basename="menu")
router.register(r"menu-items", views.MenuItemViewSet, basename="menu-item")
router.register(r"cart", views.CartViewSet, basename="cart")
router.register(r"orders", views.OrderViewSet, basename="order")
router.register(r"addresses", views.AddressViewSet, basename="address")
router.register(r"delivery-tasks", views.DeliveryTaskViewSet, basename="delivery-task")
router.register(r"support-tickets", views.SupportTicketViewSet, basename="support-ticket")
router.register(r"platform-config", views.PlatformConfigViewSet, basename="platform-config")
router.register(r"users", views.UserAdminViewSet, basename="user-admin")
router.register(r"roles", views.RoleViewSet, basename="role")

urlpatterns = [
    path("demo-media/<slug:slug>.svg", serve_demo_media),
    path("health/", views.health),
    path("auth/register/", views.register),
    path("auth/login/", views.login),
    path("auth/me/", views.me),
    path("auth/profile-preferences/", views.profile_preferences),
    path("catalog-hero/", views.catalog_hero),
    path("search/", views.search),
    path("reports/summary/", views.report_summary),
    path("", include(router.urls)),
]
