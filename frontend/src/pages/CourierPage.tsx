import { useEffect, useState } from "react";
import { api, type DeliveryTask } from "../api";
import { useAuth } from "../auth";

const FLOW = [
  "assigned",
  "en_route_to_restaurant",
  "picked_up",
  "en_route_to_customer",
  "delivered",
];

export default function CourierPage() {
  const { token, user } = useAuth();
  const [tasks, setTasks] = useState<DeliveryTask[]>([]);

  const load = () => token && api.deliveryTasks(token).then((d) => setTasks(d.results || []));

  useEffect(load, [token]);

  const nextStatus = (current: string) => {
    const i = FLOW.indexOf(current);
    return i >= 0 && i < FLOW.length - 1 ? FLOW[i + 1] : null;
  };

  const advance = async (task: DeliveryTask) => {
    if (!token) return;
    const ns = nextStatus(task.status) || "delivered";
    const updated = await api.deliveryStatus(token, task.id, ns, {
      confirmation_code: "1234",
    });
    setTasks((prev) => prev.map((t) => (t.id === task.id ? updated : t)));
  };

  if (user?.user_type !== "courier" && user?.user_type !== "admin") {
    return <p className="error">Courier access only. Sign in as courier@marketplace.test</p>;
  }

  return (
    <div className="stack">
      <h1 style={{ fontFamily: "Fraunces, serif" }}>Delivery tasks</h1>
      {tasks.length === 0 && (
        <p className="muted">No assigned tasks. Admins can assign from API.</p>
      )}
      {tasks.map((t) => (
        <div key={t.id} className="card">
          <strong>Task #{t.id}</strong>
          <p className="muted">{t.dropoff_address}</p>
          <span className="pill">{t.status}</span>
          <p className="muted">Order #{t.order_summary?.id}</p>
          {t.status !== "delivered" && (
            <button type="button" className="btn primary" onClick={() => advance(t)}>
              Update status
            </button>
          )}
        </div>
      ))}
    </div>
  );
}
