/**
 * API client for the FastAPI backend.
 * All functions return typed responses.
 */

import axios from "axios";

const BASE_URL = process.env.NEXT_PUBLIC_API_URL || "http://localhost:8000/api";

const api = axios.create({
  baseURL: BASE_URL,
  headers: { "Content-Type": "application/json" },
  timeout: 180_000, // LLM calls can be slow
});

// Normalize error messages from the backend
api.interceptors.response.use(
  (res) => res,
  (err) => {
    const detail = err?.response?.data?.detail;
    if (detail) {
      const message = Array.isArray(detail)
        ? detail.map((d: { msg?: string }) => d.msg ?? String(d)).join(", ")
        : String(detail);
      return Promise.reject(new Error(message));
    }
    if (err?.code === "ECONNABORTED") {
      return Promise.reject(new Error("Request timed out. Please try again."));
    }
    if (!err?.response) {
      return Promise.reject(new Error("Cannot reach the server. Is the backend running?"));
    }
    return Promise.reject(err);
  }
);

// ── Types ──────────────────────────────────────────────────────────────────────

export interface Product {
  id: number;
  name: string;
  slug: string;
  brand: string;
  price: number;
  original_price: number | null;
  discount_percent: number;
  rating: number;
  review_count: number;
  in_stock: boolean;
  image_url: string | null;
  category: string | null;
  tags: string[];
  description?: string;
  features?: Record<string, string>;
  specifications?: Record<string, string>;
  stock_qty?: number;
}

export interface CartItem {
  cart_item_id: number;
  product_id: number;
  name: string;
  brand: string;
  quantity: number;
  unit_price: number;
  line_total: number;
  image_url: string | null;
}

export interface Cart {
  items: CartItem[];
  item_count: number;
  subtotal: number;
  subtotal_display: string;
  message?: string;
}

export interface ChatResponse {
  response: string;
  intent: string;
  tool_calls: Array<{ tool: string; args: Record<string, unknown> }>;
  session_id: string;
}

export interface Order {
  order_id: number;
  order_number: string;
  status: string;
  total: number;
  item_count?: number;
  placed_at?: string;
  items?: Array<{ name: string; quantity: number; price: number }>;
  shipping_address?: string;
  estimated_delivery?: string;
  timeline?: Array<{ step: string; timestamp: string; completed: boolean }>;
}

// ── Chat ───────────────────────────────────────────────────────────────────────

export async function sendChatMessage(
  message: string,
  sessionId: string,
  userId?: number
): Promise<ChatResponse> {
  const { data } = await api.post<ChatResponse>("/chat", {
    message,
    session_id: sessionId,
    user_id: userId ?? 1,
  });
  return data;
}

// ── Products ───────────────────────────────────────────────────────────────────

export async function fetchProducts(params?: {
  q?: string;
  category?: string;
  brand?: string;
  min_price?: number;
  max_price?: number;
  limit?: number;
}): Promise<{ products: Product[]; count: number }> {
  const { data } = await api.get("/products", { params });
  return data;
}

export async function fetchProduct(id: number): Promise<Product> {
  const { data } = await api.get<Product>(`/products/${id}`);
  return data;
}

// ── Cart ───────────────────────────────────────────────────────────────────────

export async function fetchCart(userId?: number): Promise<Cart> {
  const { data } = await api.get<Cart>("/cart", { params: { user_id: userId ?? 1 } });
  return data;
}

export async function addToCart(
  productId: number,
  quantity = 1,
  userId?: number
): Promise<{ success: boolean; message: string }> {
  const { data } = await api.post("/cart/add", {
    product_id: productId,
    user_id: userId ?? 1,
    quantity,
  });
  return data;
}

export async function removeFromCart(
  productId: number,
  userId?: number
): Promise<{ success: boolean; message: string }> {
  const { data } = await api.delete(`/cart/${productId}`, {
    params: { user_id: userId ?? 1 },
  });
  return data;
}

// ── Checkout ───────────────────────────────────────────────────────────────────

export async function checkoutCart(
  userId?: number,
  shippingAddress?: string
): Promise<Order & { success: boolean; message: string }> {
  const { data } = await api.post("/checkout", {
    user_id: userId ?? 1,
    shipping_address: shippingAddress,
  });
  return data;
}

// ── Orders ─────────────────────────────────────────────────────────────────────

export async function fetchOrders(userId?: number): Promise<{ orders: Order[]; count: number }> {
  const { data } = await api.get("/orders", { params: { user_id: userId ?? 1 } });
  return data;
}

export async function fetchOrder(
  orderIdentifier: string,
  userId?: number
): Promise<Order & { found: boolean }> {
  const { data } = await api.get(`/orders/${orderIdentifier}`, {
    params: { user_id: userId ?? 1 },
  });
  return data;
}

// ── Recommendations ─────────────────────────────────────────────────────────────

export async function fetchRecommendations(userId?: number, limit = 5) {
  const { data } = await api.get("/recommendations", {
    params: { user_id: userId ?? 1, limit },
  });
  return data as { recommendations: Product[]; source: string; count: number };
}

export async function fetchBoughtTogether(productId: number, limit = 4) {
  const { data } = await api.get(`/products/${productId}/bought-together`, {
    params: { limit },
  });
  return data as { products: Product[]; count: number };
}
