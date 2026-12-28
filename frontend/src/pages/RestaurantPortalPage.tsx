import { useEffect, useState } from "react";
import { api, type Order } from "../api";
import { useAuth } from "../auth";

const NEXT: Record<string, string> = {
  confirmed: "in_preparation",
  in_preparation: "ready_for_pickup",
  ready_for_pickup: "out_for_delivery",
};

export default function RestaurantPortalPage() {
  const { token, user } = useAuth();
  const [orders, setOrders] = useState<Order[]>([]);

  useEffect(() => {
    if (!token) return;
    api.orders(token).then((d) => setOrders(d.results || []));
  }, [token]);

  const advance = async (order: Order) => {
    if (!token) return;
    const next = NEXT[order.status];
    if (!next) return;
    const updated = await api.orderStatus(token, order.id, next);
    setOrders((prev) => prev.map((o) => (o.id === order.id ? updated : o)));
  };

  if (user?.user_type !== "restaurant_staff" && user?.user_type !== "admin") {
    return <p className="error">Restaurant staff access only.</p>;
  }

  return (
    <div className="stack">
      <h1 style={{ fontFamily: "Fraunces, serif" }}>Kitchen console</h1>
      <p className="muted">Accept and progress incoming orders.</p>
      {orders.map((o) => (
        <div key={o.id} className="card">
          <div className="row" style={{ justifyContent: "space-between" }}>
            <strong>Order #{o.id}</strong>
            <span className="pill">{o.status}</span>
          </div>
          <p className="muted">${o.total_amount}</p>
          {NEXT[o.status] && (
            <button type="button" className="btn primary" onClick={() => advance(o)}>
              Mark {NEXT[o.status].replace(/_/g, " ")}
            </button>
          )}
        </div>
      ))}
    </div>
  );
}
