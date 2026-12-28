import { useEffect, useState } from "react";
import { useNavigate, useParams } from "react-router-dom";
import { api, type Menu, type RestaurantDetail } from "../api";
import { useAuth } from "../auth";
import { onImageError } from "../imageFallback";
import { resolveImageUrl } from "../imageUtils";

export default function RestaurantPage() {
  const { id } = useParams();
  const rid = Number(id);
  const { token } = useAuth();
  const navigate = useNavigate();
  const [restaurant, setRestaurant] = useState<RestaurantDetail | null>(null);
  const [menu, setMenu] = useState<Menu | null>(null);
  const [message, setMessage] = useState("");
  const [error, setError] = useState("");

  useEffect(() => {
    if (!rid) return;
    Promise.all([api.restaurant(rid), api.restaurantMenu(rid)])
      .then(([r, m]) => {
        setRestaurant(r);
        setMenu(m);
      })
      .catch((e) => setError(e.message));
  }, [rid]);

  const addToCart = async (menuItemId: number) => {
    if (!token) {
      navigate("/login");
      return;
    }
    try {
      await api.cartAdd(token, { menu_item_id: menuItemId, quantity: 1 });
      setMessage("Added to cart");
    } catch (e) {
      setError(e instanceof Error ? e.message : "Failed to add");
    }
  };

  if (error) return <p className="error">{error}</p>;
  if (!restaurant) return <p className="muted">Loading restaurant…</p>;

  return (
    <div className="stack">
      <img
        src={resolveImageUrl(restaurant.image_url, "cover")}
        alt=""
        className="restaurant-hero-img"
        loading="lazy"
        referrerPolicy="no-referrer"
        onError={(e) => onImageError(e, "cover")}
      />
      <div className="panel">
        <div className="row" style={{ justifyContent: "space-between" }}>
          <div>
            <h1 style={{ margin: 0, fontFamily: "Fraunces, serif" }}>{restaurant.name}</h1>
            <p className="muted">{restaurant.description}</p>
          </div>
          <span className={`pill ${restaurant.is_open ? "" : "closed"}`}>
            {restaurant.is_open ? "Accepting orders" : "Closed"}
          </span>
        </div>
        <p className="muted">
          Min. order ${restaurant.minimum_order_value} · {restaurant.cuisines.join(" · ")}
        </p>
        {message && <p className="pill">{message}</p>}
      </div>

      <h2 className="section-title" style={{ marginTop: 0 }}>
        Menu
      </h2>
      {menu?.sections.map((section) => (
        <div key={section.id} className="panel">
          <h3>{section.name}</h3>
          {section.items.map((item) => (
            <div key={item.id} className="menu-item-row">
              <img
                src={resolveImageUrl(item.image_url, "item")}
                alt=""
                className="menu-item-thumb"
                loading="lazy"
                referrerPolicy="no-referrer"
                onError={(e) => onImageError(e, "item")}
              />
              <div className="menu-item-body">
                <strong>{item.name}</strong>
                <p className="muted" style={{ margin: "0.25rem 0" }}>
                  {item.description}
                </p>
                {!item.is_available && <span className="pill closed">Unavailable</span>}
              </div>
              <div className="row menu-item-actions">
                <span>${item.base_price}</span>
                <button
                  type="button"
                  className="btn secondary"
                  disabled={!item.is_available}
                  onClick={() => addToCart(item.id)}
                >
                  Add
                </button>
              </div>
            </div>
          ))}
        </div>
      ))}
    </div>
  );
}
