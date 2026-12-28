import { useEffect, useState } from "react";
import { api, type SupportTicket } from "../api";
import { useAuth } from "../auth";

export default function SupportPage() {
  const { token } = useAuth();
  const [tickets, setTickets] = useState<SupportTicket[]>([]);
  const [category, setCategory] = useState("order");
  const [description, setDescription] = useState("");

  const load = () => token && api.supportTickets(token).then((d) => setTickets(d.results || []));

  useEffect(load, [token]);

  const submit = async (e: React.FormEvent) => {
    e.preventDefault();
    if (!token) return;
    await api.createTicket(token, { category, description, priority: "normal" });
    setDescription("");
    load();
  };

  return (
    <div className="stack">
      <h1 style={{ fontFamily: "Fraunces, serif" }}>Support</h1>
      <form className="panel stack" onSubmit={submit}>
        <select value={category} onChange={(e) => setCategory(e.target.value)}>
          <option value="order">Order</option>
          <option value="delivery">Delivery</option>
          <option value="payment">Payment</option>
          <option value="app">Application</option>
        </select>
        <textarea
          required
          rows={4}
          value={description}
          onChange={(e) => setDescription(e.target.value)}
          placeholder="Describe your issue…"
        />
        <button type="submit" className="btn primary">
          Submit ticket
        </button>
      </form>
      {tickets.map((t) => (
        <div key={t.id} className="card">
          <strong>#{t.id} · {t.category}</strong>
          <p className="muted">{t.description}</p>
          <span className="pill">{t.status}</span>
        </div>
      ))}
    </div>
  );
}
