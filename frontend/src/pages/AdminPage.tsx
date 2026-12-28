import { useEffect, useState } from "react";
import { api, type ReportSummary, type Restaurant } from "../api";
import { useAuth } from "../auth";

export default function AdminPage() {
  const { token, user } = useAuth();
  const [restaurants, setRestaurants] = useState<Restaurant[]>([]);
  const [report, setReport] = useState<ReportSummary | null>(null);

  const loadRestaurants = () => {
    if (!token) return;
    fetch("/api/restaurants/?all=1", { headers: { Authorization: `Bearer ${token}` } })
      .then((r) => r.json())
      .then((d) => setRestaurants(d.results || []));
  };

  useEffect(() => {
    if (!token || user?.user_type !== "admin") return;
    loadRestaurants();
    api.reportSummary(token).then(setReport);
  }, [token, user]);

  const approve = async (id: number) => {
    if (!token) return;
    await api.approveRestaurant(token, id);
    loadRestaurants();
  };

  if (user?.user_type !== "admin") {
    return <p className="error">Admin only. Use admin@marketplace.test / AdminPass123!</p>
  }

  return (
    <div className="stack">
      <h1 style={{ fontFamily: "Fraunces, serif" }}>Platform admin</h1>
      {report && (
        <div className="stat-grid">
          <div className="stat">
            <span className="muted">Orders</span>
            <strong>{report.order_count}</strong>
          </div>
          <div className="stat">
            <span className="muted">Revenue</span>
            <strong>${report.gross_revenue}</strong>
          </div>
          <div className="stat">
            <span className="muted">Cancellations</span>
            <strong>{report.cancellations}</strong>
          </div>
        </div>
      )}
      <h2 className="section-title">Restaurants</h2>
      {restaurants.map((r) => (
        <div key={r.id} className="card row" style={{ justifyContent: "space-between" }}>
          <div>
            <strong>{r.name}</strong>
            <p className="muted">{r.description}</p>
          </div>
          <div className="row">
            <span className="pill">{r.is_open ? "open" : "closed"}</span>
            <button type="button" className="btn secondary" onClick={() => approve(r.id)}>
              Approve for production
            </button>
          </div>
        </div>
      ))}
    </div>
  );
}
