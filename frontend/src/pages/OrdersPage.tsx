import { useEffect, useState } from "react";
import { api, type Order } from "../api";
import { useAuth } from "../auth";

export default function OrdersPage() {
  const { token } = useAuth();
  const [orders, setOrders] = useState<Order[]>([]);

  useEffect(() => {
    if (!token) return;
    api.orders(token).then((d) => setOrders(d.results || []));
  }, [token]);

  const cancel = (id: number) => {
    if (!token) return;
    fetch(`/api/orders/${id}/cancel/`, {
      method: "POST",
      headers: { Authorization: `Bearer ${token}`, "Content-Type": "application/json" },
      body: JSON.stringify({ reason: "Customer request" }),
    }).then(() => api.orders(token).then((d) => setOrders(d.results || [])));
  };

  return (
    <div className="stack">
      <h1 style={{ fontFamily: "Fraunces, serif" }}>Order history</h1>
      {orders.map((o) => (
        <div key={o.id} className="card">
          <div className="row" style={{ justifyContent: "space-between" }}>
            <strong>
              #{o.id} · {o.restaurant_name}
            </strong>
            <span className="pill">{o.status}</span>
          </div>
          <p className="muted">Total ${o.total_amount}</p>
          <ul className="muted">
            {o.items?.map((i, idx) => (
              <li key={idx}>
                {i.name} × {i.quantity}
              </li>
            ))}
          </ul>
          {o.status !== "delivered" && o.status !== "cancelled" && (
            <button type="button" className="btn ghost" onClick={() => cancel(o.id)}>
              Cancel order
            </button>
          )}
        </div>
      ))}
      {!orders.length && <p className="muted">No orders yet.</p>}
    </div>
  );
}
