import { useEffect, useState } from "react";
import { Link } from "react-router-dom";
import { api, type Address, type Cart } from "../api";
import { useAuth } from "../auth";
import { onImageError } from "../imageFallback";
import { resolveImageUrl } from "../imageUtils";

function PriceLine({
  label,
  value,
  accent,
  prefix = "",
}: {
  label: string;
  value: string;
  accent?: boolean;
  prefix?: string;
}) {
  return (
    <div className="row" style={{ justifyContent: "space-between", width: "100%" }}>
      <span>{label}</span>
      <span style={accent ? { color: "var(--accent-2)" } : undefined}>
        {prefix}${value}
      </span>
    </div>
  );
}

export default function CartPage() {
  const { token } = useAuth();
  const [cart, setCart] = useState<Cart | null>(null);
  const [addresses, setAddresses] = useState<Address[]>([]);
  const [addressId, setAddressId] = useState<number | "">("");
  const [instructions, setInstructions] = useState("");
  const [error, setError] = useState("");
  const [success, setSuccess] = useState("");

  const refresh = () => {
    if (!token) return;
    api.cart(token).then(setCart).catch((e) => setError(e.message));
    api.addresses(token).then((d) => {
      const list = d.results || [];
      setAddresses(list);
      const def = list.find((a) => a.is_default) || list[0];
      if (def) setAddressId(def.id);
    });
  };

  useEffect(refresh, [token]);

  const checkout = async () => {
    if (!token || !addressId) return;
    setError("");
    try {
      const order = await api.checkout(token, {
        delivery_address_id: addressId,
        payment_token: "tok_visa",
        instructions,
      });
      setSuccess(`Order #${order.id} confirmed — ${order.status}`);
      refresh();
    } catch (e) {
      setError(e instanceof Error ? e.message : "Checkout failed");
    }
  };

  if (!cart) return <p className="muted">Loading cart…</p>;

  return (
    <div className="stack">
      <h1 style={{ fontFamily: "Fraunces, serif" }}>Your cart</h1>
      {cart.restaurant_name && <p className="muted">Ordering from {cart.restaurant_name}</p>}
      {!cart.items.length ? (
        <p className="muted">
          Cart is empty. <Link to="/">Browse restaurants</Link>
        </p>
      ) : (
        <>
          <div className="panel stack">
            {cart.items.map((item) => (
              <div key={item.id} className="row" style={{ justifyContent: "space-between", alignItems: "center" }}>
                <span className="row" style={{ alignItems: "center", gap: "0.75rem" }}>
                  <img
                    src={resolveImageUrl(item.image_url, "item")}
                    alt=""
                    className="menu-item-thumb"
                    loading="lazy"
                    referrerPolicy="no-referrer"
                    onError={(e) => onImageError(e, "item")}
                  />
                  {item.menu_item_name} × {item.quantity}
                </span>
                <div className="row" style={{ alignItems: "center" }}>
                  <span>${item.total_price}</span>
                  <button
                    type="button"
                    className="btn ghost"
                    onClick={() =>
                      token &&
                      api.cartRemove(token, { item_id: item.id }).then(() => refresh())
                    }
                  >
                    Remove
                  </button>
                </div>
              </div>
            ))}
            {cart.pricing_preview && (
              <div className="muted stack" style={{ gap: "0.35rem" }}>
                <PriceLine label="Subtotal" value={cart.pricing_preview.subtotal} />
                {typeof cart.pricing_preview.discount_amount === "string" &&
                  cart.pricing_preview.discount_amount !== "0.00" && (
                    <PriceLine
                      label={`Marketplace+ (${String(cart.pricing_preview.marketplace_plus_percent || "15")}%)`}
                      value={cart.pricing_preview.discount_amount}
                      prefix="-"
                      accent
                    />
                  )}
                {cart.pricing_preview.tax_amount && (
                  <PriceLine label="Tax" value={cart.pricing_preview.tax_amount} />
                )}
                {cart.pricing_preview.delivery_fee_amount && (
                  <PriceLine label="Delivery" value={cart.pricing_preview.delivery_fee_amount} />
                )}
                {cart.pricing_preview.total_amount && (
                  <strong>Estimated total ${cart.pricing_preview.total_amount}</strong>
                )}
              </div>
            )}
          </div>
          <div className="panel stack">
            <label>
              Delivery address
              <select
                value={addressId}
                onChange={(e) => setAddressId(Number(e.target.value))}
                style={{ width: "100%", marginTop: 6 }}
              >
                {addresses.map((a) => (
                  <option key={a.id} value={a.id}>
                    {a.label || a.street}, {a.city}
                  </option>
                ))}
              </select>
            </label>
            <textarea
              placeholder="Order instructions (allergies, door code…)"
              value={instructions}
              onChange={(e) => setInstructions(e.target.value)}
              rows={3}
            />
            {error && <p className="error">{error}</p>}
            {success && <p className="pill">{success}</p>}
            <button type="button" className="btn primary" onClick={checkout}>
              Place order
            </button>
            <p className="muted">Use payment token tok_visa (demo). Use decline to test failure.</p>
          </div>
        </>
      )}
    </div>
  );
}
