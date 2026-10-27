"use client";

import {
  createContext,
  useContext,
  useState,
  useCallback,
  type ReactNode,
} from "react";
import { useAuth } from "./AuthContext";

export interface OrderItem {
  productId: string;
  name: string;
  price: number;
  quantity: number;
}

export type OrderStatus = "pending" | "preparing" | "out_for_delivery" | "delivered" | "cancelled";

export interface Order {
  id: string;
  userId: string;
  userName: string;
  items: OrderItem[];
  total: number;
  status: OrderStatus;
  address: string;
  createdAt: string;
  paymentMethod?: "cod" | "smartgateway";
  paymentStatus?: "pending" | "paid" | "failed";
  paymentId?: string;
  gatewayOrderId?: string;
}

interface PlaceOrderOptions {
  paymentMethod?: "cod" | "smartgateway";
  paymentStatus?: "pending" | "paid" | "failed";
  paymentId?: string;
  gatewayOrderId?: string;
  existingOrderId?: string;
}

interface OrderContextType {
  orders: Order[];
  loading: boolean;
  placeOrder: (
    items: OrderItem[],
    total: number,
    address: string,
    options?: PlaceOrderOptions
  ) => Promise<{ error?: string; orderId?: string }>;
  fetchMyOrders: () => Promise<void>;
  fetchAllOrders: () => Promise<void>;
  updateOrderStatus: (orderId: string, status: OrderStatus) => Promise<{ error?: string }>;
  updateOrderPayment: (
    orderId: string,
    paymentStatus: "pending" | "paid" | "failed",
    paymentId?: string
  ) => Promise<{ error?: string }>;
}

const OrderContext = createContext<OrderContextType>({
  orders: [],
  loading: false,
  placeOrder: async () => ({}),
  fetchMyOrders: async () => {},
  fetchAllOrders: async () => {},
  updateOrderStatus: async () => ({}),
  updateOrderPayment: async () => ({}),
});

function dbToOrder(row: Record<string, unknown>): Order {
  return {
    id: row.id as string,
    userId: (row.user_id as string) || "",
    userName: (row.user_name as string) || "Customer",
    items: (row.items as OrderItem[]) || [],
    total: Number(row.total) || 0,
    status: (row.status as OrderStatus) || "pending",
    address: (row.address as string) || "",
    createdAt: (row.created_at as string) || new Date().toISOString(),
    paymentMethod: (row.payment_method as "cod" | "smartgateway") || "cod",
    paymentStatus: (row.payment_status as "pending" | "paid" | "failed") || "pending",
    paymentId: row.payment_id as string | undefined,
    gatewayOrderId: row.gateway_order_id as string | undefined,
  };
}

export function OrderProvider({ children }: { children: ReactNode }) {
  const [orders, setOrders] = useState<Order[]>([]);
  const [loading, setLoading] = useState(false);
  const { user, getAuthHeaders } = useAuth();

  const placeOrder = useCallback(
    async (
      items: OrderItem[],
      _total: number,
      address: string,
      options: PlaceOrderOptions = {}
    ) => {
      if (!user) return { error: "You must be logged in to place an order" };

      // H2 fix: Remove all direct database write fallbacks.
      // All order creations route exclusively through the authenticated /api/orders/place endpoint.
      try {
        const authHeaders = await getAuthHeaders();
        const res = await fetch("/api/orders/place", {
          method: "POST",
          headers: {
            "Content-Type": "application/json",
            ...authHeaders,
          },
          body: JSON.stringify({
            items: items.map((i) => ({
              productId: i.productId,
              quantity: i.quantity,
            })),
            address,
            payment_method: options.paymentMethod || "cod",
            requestedOrderId: options.existingOrderId,
          }),
        });

        const json = await res.json();
        if (res.ok && json.success) {
          return { orderId: json.orderId };
        }
        return { error: json.error || "Failed to place order" };
      } catch (err: unknown) {
        const msg = err instanceof Error ? err.message : "Network error placing order";
        return { error: msg };
      }
    },
    [user, getAuthHeaders]
  );

  const fetchMyOrders = useCallback(async () => {
    if (!user) {
      setOrders([]);
      return;
    }
    setLoading(true);

    // C2 fix: Fetch strictly from dedicated /api/orders/mine endpoint with auth token.
    // Removed the insecure "download all orders from /api/admin/orders and filter in browser" fallback.
    try {
      const authHeaders = await getAuthHeaders();
      const res = await fetch("/api/orders/mine", {
        headers: authHeaders,
      });

      if (res.ok) {
        const json = await res.json();
        if (json.orders) {
          setOrders(json.orders.map(dbToOrder));
        }
      } else {
        setOrders([]);
      }
    } catch {
      setOrders([]);
    } finally {
      setLoading(false);
    }
  }, [user, getAuthHeaders]);

  const fetchAllOrders = useCallback(async () => {
    setLoading(true);

    // C2 fix: Requires verified admin credentials
    try {
      const authHeaders = await getAuthHeaders();
      const res = await fetch("/api/admin/orders", {
        headers: authHeaders,
      });

      if (res.ok) {
        const json = await res.json();
        if (json.orders) {
          setOrders(json.orders.map(dbToOrder));
        }
      } else {
        setOrders([]);
      }
    } catch {
      setOrders([]);
    } finally {
      setLoading(false);
    }
  }, [getAuthHeaders]);

  const updateOrderStatus = useCallback(
    async (orderId: string, status: OrderStatus) => {
      // H2 fix: Update order status strictly via server endpoint, no direct DB write
      try {
        const authHeaders = await getAuthHeaders();
        const res = await fetch("/api/admin/orders", {
          method: "PATCH",
          headers: {
            "Content-Type": "application/json",
            ...authHeaders,
          },
          body: JSON.stringify({ orderId, status }),
        });

        const json = await res.json();
        if (res.ok && json.success) {
          setOrders((prev) =>
            prev.map((o) => (o.id === orderId ? { ...o, status } : o))
          );
          return {};
        }
        return { error: json.error || "Failed to update order status" };
      } catch (err: unknown) {
        const msg = err instanceof Error ? err.message : "Failed to update order status";
        return { error: msg };
      }
    },
    [getAuthHeaders]
  );

  const updateOrderPayment = useCallback(
    async (
      orderId: string,
      paymentStatus: "pending" | "paid" | "failed",
      paymentId?: string
    ) => {
      // Optimistic local state reflection for customer UI; actual database mutation is secured server-side
      setOrders((prev) =>
        prev.map((o) =>
          o.id === orderId
            ? {
                ...o,
                paymentStatus,
                paymentId: paymentId || o.paymentId,
                status: paymentStatus === "paid" ? "preparing" : o.status,
              }
            : o
        )
      );
      return {};
    },
    []
  );

  return (
    <OrderContext.Provider
      value={{
        orders,
        loading,
        placeOrder,
        fetchMyOrders,
        fetchAllOrders,
        updateOrderStatus,
        updateOrderPayment,
      }}
    >
      {children}
    </OrderContext.Provider>
  );
}

export function useOrders() {
  return useContext(OrderContext);
}
