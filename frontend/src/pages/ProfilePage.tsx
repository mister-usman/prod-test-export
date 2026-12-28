import { useEffect, useState } from "react";
import { api, type Address } from "../api";
import { useAuth } from "../auth";

export default function ProfilePage() {
  const { token, user } = useAuth();
  const [addresses, setAddresses] = useState<Address[]>([]);
  const [street, setStreet] = useState("");
  const [city, setCity] = useState("San Francisco");
  const [plus, setPlus] = useState(false);
  const [plusPercent, setPlusPercent] = useState("15");
  const [savingPlus, setSavingPlus] = useState(false);

  const load = () => {
    if (!token) return;
    api.addresses(token).then((d) => setAddresses(d.results || []));
    api.me(token).then((u) => {
      setPlus(!!u.profile?.marketplace_plus);
      if (u.profile?.marketplace_plus_discount_percent) {
        setPlusPercent(u.profile.marketplace_plus_discount_percent);
      }
    });
  };

  useEffect(load, [token]);

  useEffect(() => {
    if (user?.profile) {
      setPlus(!!user.profile.marketplace_plus);
      if (user.profile.marketplace_plus_discount_percent) {
        setPlusPercent(user.profile.marketplace_plus_discount_percent);
      }
    }
  }, [user]);

  const addAddress = async () => {
    if (!token) return;
    await api.createAddress(token, {
      street,
      city,
      postal_code: "94105",
      label: "Saved",
      is_default: addresses.length === 0,
      latitude: 37.79,
      longitude: -122.39,
    });
    setStreet("");
    load();
  };

  const togglePlus = async () => {
    if (!token) return;
    setSavingPlus(true);
    try {
      const next = !plus;
      const res = await api.updateProfilePreferences(token, { marketplace_plus: next });
      setPlus(res.marketplace_plus);
      setPlusPercent(res.marketplace_plus_discount_percent);
    } finally {
      setSavingPlus(false);
    }
  };

  return (
    <div className="stack">
      <h1 style={{ fontFamily: "Fraunces, serif" }}>Profile</h1>
      <div className="panel">
        <p>
          <strong>{user?.name}</strong>
        </p>
        <p className="muted">{user?.email}</p>
        <p className="pill">{user?.user_type}</p>
      </div>

      {user?.user_type === "customer" && (
        <div className="panel stack">
          <h2 style={{ margin: 0, fontSize: "1.1rem" }}>Marketplace+</h2>
          <p className="muted">
            Subscribers save {plusPercent}% on order subtotals at checkout (restaurant promos still apply
            separately).
          </p>
          <div className="row" style={{ justifyContent: "space-between" }}>
            <span className={plus ? "pill promo" : "pill"}>
              {plus ? `Active · ${plusPercent}% off` : "Not subscribed"}
            </span>
            <button type="button" className="btn secondary" disabled={savingPlus} onClick={togglePlus}>
              {plus ? "Cancel subscription" : "Subscribe (demo)"}
            </button>
          </div>
        </div>
      )}

      <h2 className="section-title">Delivery addresses</h2>
      {addresses.map((a) => (
        <div key={a.id} className="card">
          {a.street}, {a.city} {a.postal_code}
        </div>
      ))}
      <div className="panel stack">
        <input placeholder="Street" value={street} onChange={(e) => setStreet(e.target.value)} />
        <input value={city} onChange={(e) => setCity(e.target.value)} />
        <button type="button" className="btn secondary" onClick={addAddress}>
          Add address
        </button>
      </div>
    </div>
  );
}