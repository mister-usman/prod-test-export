"""Resolve stored or generated image URLs for API responses."""

from marketplace.demo_images import catalog_hero_image, menu_item_thumb, restaurant_cover


_BROKEN_UNSPLASH_FRAGMENTS = (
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


def _is_legacy_demo_media(url: str) -> bool:
    return bool(url) and (
        url.startswith("/api/demo-media/")
        or ("demo-media" in url and url.startswith(("http://", "https://")))
    )


def _stored_url_needs_refresh(url: str) -> bool:
    if not (url or "").strip():
        return True
    if _is_legacy_demo_media(url):
        return True
    return any(fragment in url for fragment in _BROKEN_UNSPLASH_FRAGMENTS)


def normalize_restaurant_image_url(restaurant) -> str:
    url = (getattr(restaurant, "image_url", None) or "").strip()
    if url.startswith("/images/") and not _stored_url_needs_refresh(url):
        return url
    if url.startswith(("http://", "https://")) and not _stored_url_needs_refresh(url):
        return url
    return restaurant_cover(restaurant.name)


def normalize_menu_item_image_url(item) -> str:
    url = (getattr(item, "image_url", None) or "").strip()
    restaurant_name = item.menu_section.menu.restaurant.name
    if url.startswith("/images/") and not _stored_url_needs_refresh(url):
        return url
    if url.startswith(("http://", "https://")) and not _stored_url_needs_refresh(url):
        return url
    return menu_item_thumb(restaurant_name, item.name)


def normalize_catalog_hero_url() -> str:
    return catalog_hero_image()