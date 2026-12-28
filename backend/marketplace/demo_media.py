import hashlib
import html
from urllib.parse import quote

from django.http import HttpResponse
from django.views.decorators.http import require_GET


def demo_media_url(slug: str, label: str, variant: str = "item") -> str:
    """Same-origin image URL so previews work without external CDNs."""
    return f"/api/demo-media/{slug}.svg?label={quote(label)}&variant={variant}"


@require_GET
def serve_demo_media(request, slug: str):
    label = (request.GET.get("label") or "Marketplace").strip()[:48]
    variant = request.GET.get("variant", "item")
    if variant == "cover":
        width, height = 800, 480
    elif variant == "hero":
        width, height = 1400, 560
    else:
        width, height = 480, 320

    digest = hashlib.sha256(slug.encode()).hexdigest()
    hue = int(digest[:6], 16) % 360
    hue2 = (hue + 42) % 360
    c1 = f"hsl({hue}, 62%, 42%)"
    c2 = f"hsl({hue2}, 55%, 28%)"
    accent = f"hsl({hue}, 70%, 68%)"
    safe_label = html.escape(label)
    word = safe_label.split()[0] if safe_label else "Food"
    if variant == "item":
        icon = "🍽"
        decor = f'<ellipse cx="{width * 0.5}" cy="{height * 0.72}" rx="{width * 0.22}" ry="{height * 0.06}" fill="#ffffff" opacity="0.15"/>'
    elif variant == "hero":
        icon = "🚚"
        decor = f'<rect x="{width * 0.08}" y="{height * 0.62}" width="{width * 0.84}" height="{height * 0.12}" rx="8" fill="#ffffff" opacity="0.12"/>'
    else:
        icon = "🏪"
        decor = f'<path d="M{width * 0.2} {height * 0.35} L{width * 0.5} {height * 0.18} L{width * 0.8} {height * 0.35} Z" fill="#ffffff" opacity="0.18"/>'

    svg = f"""<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="{height}" viewBox="0 0 {width} {height}">
  <defs>
    <linearGradient id="g" x1="0%" y1="0%" x2="100%" y2="100%">
      <stop offset="0%" style="stop-color:{c1}"/>
      <stop offset="100%" style="stop-color:{c2}"/>
    </linearGradient>
  </defs>
  <rect width="100%" height="100%" fill="url(#g)"/>
  <circle cx="{width * 0.82}" cy="{height * 0.22}" r="{min(width, height) * 0.18}" fill="{accent}" opacity="0.35"/>
  <circle cx="{width * 0.12}" cy="{height * 0.78}" r="{min(width, height) * 0.12}" fill="#ffffff" opacity="0.12"/>
  {decor}
  <text x="{width // 2}" y="{height // 2 - 24}" text-anchor="middle" font-size="{min(width, height) * 0.14}" fill="#ffffff" opacity="0.9">{icon}</text>
  <text x="{width // 2}" y="{height // 2 + 28}" text-anchor="middle" font-family="system-ui,sans-serif" font-size="{min(width, height) * 0.055}" font-weight="600" fill="#ffffff">{word}</text>
  <text x="{width // 2}" y="{height // 2 + 52}" text-anchor="middle" font-family="system-ui,sans-serif" font-size="{min(width, height) * 0.032}" fill="#ffffff" opacity="0.85">{safe_label}</text>
</svg>"""
    response = HttpResponse(svg, content_type="image/svg+xml; charset=utf-8")
    response["Cache-Control"] = "public, max-age=86400"
    response["X-Content-Type-Options"] = "nosniff"
    return response