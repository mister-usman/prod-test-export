"""Stable demo image URLs (verified real photos from Unsplash CDN)."""

import hashlib
from urllib.parse import urlencode

# Each id was checked to return HTTP 200 from images.unsplash.com.
RESTAURANT_COVER_PHOTOS = [
    "photo-1517248135467-4c7edcad34c4",
    "photo-1552566626-52f8b828add9",
    "photo-1414235077428-338989a2e8c0",
    "photo-1555396273-367ea4eb4db5",
    "photo-1559339352-11d035aa65de",
    "photo-1551218808-94e220e084d2",
    "photo-1600891964092-4316c288032e",
    "photo-1526367790999-0150786686a2",
]

MENU_ITEM_PHOTOS = [
    "photo-1565299624946-b28f40a0ae38",
    "photo-1504674900247-0877df9cc836",
    "photo-1540189549336-e6e99c3679fe",
    "photo-1544025162-d76694265947",
    "photo-1626700051175-6818013e1d4f",
    "photo-1563379926898-05f4575a45d8",
    "photo-1513104890138-7c749659a591",
    "photo-1574071318508-1cdbab80d002",
    "photo-1555396273-367ea4eb4db5",
    "photo-1600891964092-4316c288032e",
    "photo-1414235077428-338989a2e8c0",
    "photo-1552566626-52f8b828add9",
]

HERO_PHOTOS = [
    "photo-1526367790999-0150786686a2",
    "photo-1504674900247-0877df9cc836",
    "photo-1414235077428-338989a2e8c0",
    "photo-1517248135467-4c7edcad34c4",
]


def _seed_slug(*parts: str) -> str:
    raw = "marketplace-836-" + "-".join(p.strip().lower().replace(" ", "-") for p in parts if p)
    digest = hashlib.sha256(raw.encode()).hexdigest()[:16]
    return f"mp836-{digest}"


def _pick_photo(pool: list[str], seed: str) -> str:
    idx = int(hashlib.sha256(seed.encode()).hexdigest()[:8], 16) % len(pool)
    return pool[idx]


def _unsplash_url(photo_id: str, width: int, height: int) -> str:
    params = urlencode(
        {
            "auto": "format",
            "fit": "crop",
            "w": str(width),
            "h": str(height),
            "q": "80",
        }
    )
    return f"https://images.unsplash.com/{photo_id}?{params}"


def restaurant_cover(restaurant_name: str, width: int = 800, height: int = 480) -> str:
    seed = _seed_slug("restaurant", restaurant_name)
    photo = _pick_photo(RESTAURANT_COVER_PHOTOS, seed)
    return _unsplash_url(photo, width, height)


def menu_item_thumb(restaurant_name: str, item_name: str, width: int = 480, height: int = 320) -> str:
    seed = _seed_slug("item", restaurant_name, item_name)
    photo = _pick_photo(MENU_ITEM_PHOTOS, seed)
    return _unsplash_url(photo, width, height)


def catalog_hero_image() -> str:
    seed = _seed_slug("hero", "marketplace-catalog")
    photo = _pick_photo(HERO_PHOTOS, seed)
    return _unsplash_url(photo, 1400, 560)