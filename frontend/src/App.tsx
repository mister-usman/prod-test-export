import { Link, Navigate, Route, Routes } from "react-router-dom";
import { useAuth } from "./auth";
import AdminPage from "./pages/AdminPage";
import CartPage from "./pages/CartPage";
import CatalogPage from "./pages/CatalogPage";
import CourierPage from "./pages/CourierPage";
import LoginPage from "./pages/LoginPage";
import OrdersPage from "./pages/OrdersPage";
import ProfilePage from "./pages/ProfilePage";
import RestaurantPage from "./pages/RestaurantPage";
import RestaurantPortalPage from "./pages/RestaurantPortalPage";
import SupportPage from "./pages/SupportPage";
import ThemeToggle from "./ThemeToggle";

function Shell({ children }: { children: React.ReactNode }) {
  const { user, logout } = useAuth();
  return (
    <div className="app-shell">
      <header className="topbar">
        <Link to="/" className="brand">
          <span className="brand-mark">◆</span>
          <span>
            PlateRoute
            <small>Multi-restaurant marketplace</small>
          </span>
        </Link>
        <nav className="nav-links">
          <ThemeToggle />
          <Link to="/">Discover</Link>
          <Link to="/cart">Cart</Link>
          <Link to="/orders">Orders</Link>
          {user?.user_type === "restaurant_staff" && <Link to="/restaurant-portal">Kitchen</Link>}
          {user?.user_type === "courier" && <Link to="/courier">Deliveries</Link>}
          {user?.user_type === "admin" && <Link to="/admin">Admin</Link>}
          <Link to="/support">Support</Link>
          {user ? (
            <>
              <Link to="/profile">{user.name || user.email}</Link>
              <button type="button" className="btn ghost" onClick={logout}>
                Sign out
              </button>
            </>
          ) : (
            <Link to="/login" className="btn primary">
              Sign in
            </Link>
          )}
        </nav>
      </header>
      <main className="main-content">{children}</main>
      <footer className="footer">
        Django + React + PostgreSQL · Same-origin <code>/api</code>
      </footer>
    </div>
  );
}

function RequireAuth({ children }: { children: React.ReactNode }) {
  const { token } = useAuth();
  if (!token) return <Navigate to="/login" replace />;
  return <>{children}</>;
}

export default function App() {
  return (
    <Shell>
      <Routes>
        <Route path="/" element={<CatalogPage />} />
        <Route path="/restaurants/:id" element={<RestaurantPage />} />
        <Route path="/login" element={<LoginPage />} />
        <Route
          path="/cart"
          element={
            <RequireAuth>
              <CartPage />
            </RequireAuth>
          }
        />
        <Route
          path="/orders"
          element={
            <RequireAuth>
              <OrdersPage />
            </RequireAuth>
          }
        />
        <Route
          path="/profile"
          element={
            <RequireAuth>
              <ProfilePage />
            </RequireAuth>
          }
        />
        <Route
          path="/support"
          element={
            <RequireAuth>
              <SupportPage />
            </RequireAuth>
          }
        />
        <Route
          path="/restaurant-portal"
          element={
            <RequireAuth>
              <RestaurantPortalPage />
            </RequireAuth>
          }
        />
        <Route
          path="/courier"
          element={
            <RequireAuth>
              <CourierPage />
            </RequireAuth>
          }
        />
        <Route
          path="/admin"
          element={
            <RequireAuth>
              <AdminPage />
            </RequireAuth>
          }
        />
      </Routes>
    </Shell>
  );
}
