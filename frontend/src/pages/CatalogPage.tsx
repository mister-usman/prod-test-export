import { useEffect, useState } from "react";
import { Link } from "react-router-dom";
import { api, type MenuItem, type Restaurant } from "../api";
import { useAuth } from "../auth";
import { onImageError } from "../imageFallback";
import {
  DEMO_MEDIA_FALLBACK_HERO,
  resolveImageUrl,
} from "../imageUtils";

export default function CatalogPage() {
  const { token, user } = useAuth();
  const [restaurants, setRestaurants] = useState<Restaurant[]>([]);
  const [menuHits, setMenuHits] = useState<MenuItem[]>([]);
  const [cuisines, setCuisines] = useState<{ id: number; name: string }[]>([]);
  const [heroImage, setHeroImage] = useState("");
  const [query, setQuery] = useState("");
  const [address, setAddress] = useState("100 Market St, San Francisco");
  const [cuisineFilter, setCuisineFilter] = useState("");
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState("");

  const load = (q?: string, cuisine?: string) => {
    setLoading(true);
    const params = new URLSearchParams();
    if (cuisine) params.set("cuisine", cuisine);
    const base = params.toString() ? `?${params}` : "";
    const p = q ? api.search(q) : api.restaurants(base);
    p.then((data) => {
      if ("restaurants" in data) {
        setRestaurants(data.restaurants);
        setMenuHits(data.menu_items || []);
      } else {
        setRestaurants(data.results || []);
        setMenuHits([]);
      }
    })
      .catch((e) => setError(e.message))
      .finally(() => setLoading(false));
  };

  useEffect(() => {
    load();
    api.cuisines().then((d) => setCuisines(d.results || []));
    api
      .catalogHero()
      .then((d) => setHeroImage(d.image_url))
      .catch(() => setHeroImage(DEMO_MEDIA_FALLBACK_HERO));
  }, []);

  useEffect(() => {
    load(query || undefined, cuisineFilter || undefined);
  }, [cuisineFilter]);

  const plusActive = user?.profile?.marketplace_plus;
  const plusPercent = user?.profile?.marketplace_plus_discount_percent || "15";

  return (
    <>
      <section className="hero-eats">
        <img
          className="hero-eats-bg"
          src={resolveImageUrl(heroImage, "hero") || DEMO_MEDIA_FALLBACK_HERO}
          alt=""
          aria-hidden
          referrerPolicy="no-referrer"
          onError={(e) => onImageError(e, "hero")}
        />
        <div className="hero-eats-overlay">
          <div className="hero-eats-copy">
            <span className="hero-eats-kicker">Food delivery · multi-restaurant</span>
            <h1>Go anywhere, get anything</h1>
            <p>
              Discover local kitchens, build your cart, and track delivery end to end—
              {plusActive ? (
                <strong> Marketplace+ saves you {plusPercent}% at checkout.</strong>
              ) : (
                <> subscribe to Marketplace+ for up to {plusPercent}% off every order.</>
              )}
            </p>
            <form
              className="hero-eats-search"
              onSubmit={(e) => {
                e.preventDefault();
                load(query);
              }}
            >
              <div className="hero-eats-field">
                <label className="sr-only">Delivery address</label>
                <span className="hero-eats-icon" aria-hidden>
                  📍
                </span>
                <input
                  placeholder="Enter delivery address"
                  value={address}
                  onChange={(e) => setAddress(e.target.value)}
                  aria-label="Delivery address"
                />
              </div>
              <div className="hero-eats-field hero-eats-field-grow">
                <label className="sr-only">Search</label>
                <span className="hero-eats-icon" aria-hidden>
                  🔎
                </span>
                <input
                  placeholder="Search restaurants or dishes"
                  value={query}
                  onChange={(e) => setQuery(e.target.value)}
                  aria-label="Search restaurants"
                />
              </div>
              <button type="submit" className="btn primary hero-eats-submit">
                Search
              </button>
            </form>
            {token && plusActive && (
              <div className="hero-plus-badge">Marketplace+ member · {plusPercent}% off applied at checkout</div>
            )}
          </div>
        </div>
      </section>

      {cuisines.length > 0 && (
        <div className="cuisine-rail" role="list">
          <button
            type="button"
            className={`cuisine-chip ${!cuisineFilter ? "active" : ""}`}
            onClick={() => setCuisineFilter("")}
          >
            All
          </button>
          {cuisines.map((c) => (
            <button
              key={c.id}
              type="button"
              role="listitem"
              className={`cuisine-chip ${cuisineFilter === c.name ? "active" : ""}`}
              onClick={() => setCuisineFilter(cuisineFilter === c.name ? "" : c.name)}
            >
              {c.name}
            </button>
          ))}
        </div>
      )}

      {query.trim() && menuHits.length > 0 && (
        <>
          <h2 className="section-title">Dishes matching “{query.trim()}”</h2>
          <div className="grid-cards">
            {menuHits.map((item) => (
              <div key={item.id} className="card card-restaurant">
                <img
                  src={resolveImageUrl(item.image_url, "item")}
                  alt=""
                  className="card-media"
                  loading="lazy"
                  referrerPolicy="no-referrer"
                  onError={(e) => onImageError(e, "item")}
                />
                <h3>{item.name}</h3>
                <p className="muted">{item.description}</p>
                <div className="muted">${item.base_price}</div>
              </div>
            ))}
          </div>
        </>
      )}

      <h2 className="section-title">Restaurants near you</h2>
      {error && <p className="error">{error}</p>}
      {loading ? (
        <p className="muted">Loading restaurants…</p>
      ) : (
        <div className="grid-cards">
          {restaurants.map((r) => (
            <Link key={r.id} to={`/restaurants/${r.id}`} className="card card-restaurant">
              <img
                src={resolveImageUrl(r.image_url, "cover")}
                alt=""
                className="card-media"
                loading="lazy"
                referrerPolicy="no-referrer"
                onError={(e) => onImageError(e, "cover")}
              />
              <span className={`pill ${r.is_open ? "" : "closed"}`}>
                {r.is_open ? "Open now" : "Closed"}
              </span>
              {r.promotions?.length > 0 && (
                <span className="pill promo">
                  Up to {r.promotions[0].discount_value}% off
                  {plusActive ? " · Plus stacks at checkout" : ""}
                </span>
              )}
              <h3>{r.name}</h3>
              <p className="muted">{r.description}</p>
              <div className="row muted" style={{ fontSize: "0.85rem" }}>
                <span>{r.cuisines?.join(" · ")}</span>
                <span>{r.price_range}</span>
              </div>
              <div className="muted">Min. order ${r.minimum_order_value}</div>
            </Link>
          ))}
        </div>
      )}
    </>
  );
}