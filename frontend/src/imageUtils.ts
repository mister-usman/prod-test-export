/** Remote fallbacks when a primary Unsplash URL fails to load. */
export const DEMO_MEDIA_FALLBACK_COVER =
  "https://images.unsplash.com/photo-1517248135467-4c7edcad34c4?auto=format&fit=crop&w=800&h=480&q=80";
export const DEMO_MEDIA_FALLBACK_ITEM =
  "https://images.unsplash.com/photo-1565299624946-b28f40a0ae38?auto=format&fit=crop&w=480&h=320&q=80";
export const DEMO_MEDIA_FALLBACK_HERO =
  "https://images.unsplash.com/photo-1504674900247-0877df9cc836?auto=format&fit=crop&w=1400&h=560&q=80";

export function isLegacyDemoMedia(url: string | undefined | null): boolean {
  const trimmed = (url || "").trim();
  if (!trimmed) return false;
  if (trimmed.startsWith("/api/demo-media/")) return true;
  if (trimmed.includes("demo-media")) return true;
  return false;
}

/** Normalize API image paths for catalog, restaurant, and menu views. */
export function resolveImageUrl(
  url: string | undefined | null,
  variant: "cover" | "item" | "hero" = "item",
): string {
  const trimmed = (url || "").trim();
  if (isLegacyDemoMedia(trimmed)) {
    if (variant === "cover") return DEMO_MEDIA_FALLBACK_COVER;
    if (variant === "hero") return DEMO_MEDIA_FALLBACK_HERO;
    return DEMO_MEDIA_FALLBACK_ITEM;
  }
  if (trimmed.startsWith("http://") || trimmed.startsWith("https://")) {
    return trimmed;
  }
  if (trimmed.startsWith("/images/")) {
    return trimmed;
  }
  if (variant === "cover") return DEMO_MEDIA_FALLBACK_COVER;
  if (variant === "hero") return DEMO_MEDIA_FALLBACK_HERO;
  return DEMO_MEDIA_FALLBACK_ITEM;
}