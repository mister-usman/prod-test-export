const API = "/api";

function headers(token?: string | null): HeadersInit {
  const h: Record<string, string> = { "Content-Type": "application/json" };
  if (token) h.Authorization = `Bearer ${token}`;
  return h;
}

async function request<T>(path: string, options: RequestInit = {}, token?: string | null): Promise<T> {
  const res = await fetch(`${API}${path}`, {
    ...options,
    headers: { ...headers(token), ...(options.headers as Record<string, string>) },
  });
  if (!res.ok) {
    const body = await res.json().catch(() => ({}));
    throw new Error(body.detail || res.statusText || "Request failed");
  }
  if (res.status === 204) return undefined as T;
  return res.json();
}

export const api = {
  health: () => request<{ status: string }>("/health/"),
  register: (body: object) =>
    request<{ access: string; user: User }>("/auth/register/", { method: "POST", body: JSON.stringify(body) }),
  login: (body: object) =>
    request<{ access: string; user: User }>("/auth/login/", { method: "POST", body: JSON.stringify(body) }),
  me: (token: string) => request<{ profile?: Profile } & User>("/auth/me/", {}, token),
  restaurants: (params?: string) =>
    request<Paginated<Restaurant>>(`/restaurants/${params ? `?${params}` : ""}`).then((data) =>
      Array.isArray(data) ? { results: data as unknown as Restaurant[] } : data
    ),
  restaurant: (id: number) => request<RestaurantDetail>(`/restaurants/${id}/`),
  restaurantMenu: (id: number) => request<Menu>(`/restaurants/${id}/menu/`),
  search: (q: string) => request<SearchResult>(`/search/?q=${encodeURIComponent(q)}`),
  catalogHero: () => request<{ image_url: string }>("/catalog-hero/"),
  updateProfilePreferences: (token: string, body: { marketplace_plus: boolean }) =>
    request<{ marketplace_plus: boolean; marketplace_plus_discount_percent: string }>(
      "/auth/profile-preferences/",
      { method: "PATCH", body: JSON.stringify(body) },
      token
    ),
  cuisines: () => request<Paginated<{ id: number; name: string }>>("/cuisines/"),
  cart: (token: string) => request<Cart>("/cart/", {}, token),
  cartAdd: (token: string, body: object) =>
    request<Cart>("/cart/add_item/", { method: "POST", body: JSON.stringify(body) }, token),
  cartUpdate: (token: string, body: object) =>
    request<Cart>("/cart/update_item/", { method: "POST", body: JSON.stringify(body) }, token),
  cartRemove: (token: string, body: object) =>
    request<Cart>("/cart/remove_item/", { method: "POST", body: JSON.stringify(body) }, token),
  checkout: (token: string, body: object) =>
    request<Order>("/cart/checkout/", { method: "POST", body: JSON.stringify(body) }, token),
  orders: (token: string) => request<Paginated<Order>>("/orders/", {}, token),
  orderStatus: (token: string, id: number, status: string) =>
    request<Order>(`/orders/${id}/update_status/`, { method: "POST", body: JSON.stringify({ status }) }, token),
  addresses: (token: string) => request<Paginated<Address>>("/addresses/", {}, token),
  createAddress: (token: string, body: object) =>
    request<Address>("/addresses/", { method: "POST", body: JSON.stringify(body) }, token),
  supportTickets: (token: string) => request<Paginated<SupportTicket>>("/support-tickets/", {}, token),
  createTicket: (token: string, body: object) =>
    request<SupportTicket>("/support-tickets/", { method: "POST", body: JSON.stringify(body) }, token),
  deliveryTasks: (token: string) => request<Paginated<DeliveryTask>>("/delivery-tasks/", {}, token),
  deliveryStatus: (token: string, id: number, status: string, extra?: object) =>
    request<DeliveryTask>(
      `/delivery-tasks/${id}/update_status/`,
      { method: "POST", body: JSON.stringify({ status, ...extra }) },
      token
    ),
  reportSummary: (token: string) => request<ReportSummary>("/reports/summary/", {}, token),
  adminRestaurants: (token: string) =>
    request<Paginated<Restaurant>>(`/restaurants/`, {}, token).catch(() => ({ results: [] })),
  approveRestaurant: (token: string, id: number) =>
    request<Restaurant>(`/restaurants/${id}/approve/`, { method: "POST" }, token),
};

export type User = {
  id: number;
  email: string;
  name: string;
  user_type: string;
  profile?: Profile;
};

export type Profile = {
  id: number;
  full_name: string;
  addresses: Address[];
  marketplace_plus?: boolean;
  marketplace_plus_discount_percent?: string;
};

export type Restaurant = {
  id: number;
  name: string;
  description: string;
  price_range: string;
  cuisines: string[];
  minimum_order_value: string;
  is_open: boolean;
  image_url?: string;
};

export type RestaurantDetail = Restaurant & {
  operating_hours: { day_of_week: string; open: string; close: string }[];
  promotions: { id: number; discount_type: string; discount_value: string }[];
};

export type Menu = {
  id: number;
  sections: {
    id: number;
    name: string;
    items: MenuItem[];
  }[];
};

export type MenuItem = {
  id: number;
  name: string;
  description: string;
  base_price: string;
  is_available: boolean;
  image_url?: string;
  option_groups: {
    id: number;
    name: string;
    options: { id: number; name: string; price_delta: string }[];
  }[];
};

export type Cart = {
  restaurant: number | null;
  restaurant_name?: string;
  items: {
    id: number;
    menu_item: number;
    menu_item_name: string;
    image_url?: string;
    quantity: number;
    total_price: string;
  }[];
  pricing_preview?: Record<string, string | boolean>;
};

export type Order = {
  id: number;
  restaurant_name: string;
  status: string;
  total_amount: string;
  items: { name: string; quantity: number; unit_price: string }[];
  created_at: string;
};

export type Address = {
  id: number;
  label: string;
  street: string;
  city: string;
  postal_code: string;
  is_default: boolean;
};

export type SupportTicket = {
  id: number;
  category: string;
  description: string;
  status: string;
  created_at: string;
};

export type DeliveryTask = {
  id: number;
  status: string;
  dropoff_address: string;
  order_summary: Order;
};

export type ReportSummary = {
  order_count: number;
  gross_revenue: string;
  cancellations: number;
};

type Paginated<T> = { results: T[]; count?: number };
type SearchResult = { restaurants: Restaurant[]; menu_items: MenuItem[] };
