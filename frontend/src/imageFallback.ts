import type { SyntheticEvent } from "react";
import {
  DEMO_MEDIA_FALLBACK_COVER,
  DEMO_MEDIA_FALLBACK_HERO,
  DEMO_MEDIA_FALLBACK_ITEM,
  resolveImageUrl,
} from "./imageUtils";

export type ImageVariant = "cover" | "item" | "hero";

const FALLBACK_BY_VARIANT: Record<ImageVariant, string> = {
  cover: DEMO_MEDIA_FALLBACK_COVER,
  item: DEMO_MEDIA_FALLBACK_ITEM,
  hero: DEMO_MEDIA_FALLBACK_HERO,
};

/** On load failure, swap to a verified Unsplash URL so cards never show empty media. */
export function onImageError(
  event: SyntheticEvent<HTMLImageElement>,
  variant: ImageVariant = "item",
) {
  const el = event.currentTarget;
  const resolvedFallback = resolveImageUrl(FALLBACK_BY_VARIANT[variant], variant);
  if (el.dataset.fallbackApplied === "true") {
    return;
  }
  el.dataset.fallbackApplied = "true";
  el.onerror = null;
  el.removeAttribute("srcset");
  el.src = resolvedFallback;
}