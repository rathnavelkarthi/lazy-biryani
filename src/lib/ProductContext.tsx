"use client";

import {
  createContext,
  useContext,
  useState,
  useEffect,
  useCallback,
  type ReactNode,
} from "react";
import { products as defaultProducts, type Product } from "./products";
import { useAuth } from "./AuthContext";

interface ProductContextType {
  products: Product[];
  loading: boolean;
  addProduct: (product: Product) => Promise<{ error?: string }>;
  updateProduct: (id: string, updates: Partial<Product>) => Promise<{ error?: string }>;
  deleteProduct: (id: string) => Promise<{ error?: string }>;
  toggleAvailability: (id: string) => Promise<{ error?: string }>;
  refetch: () => Promise<void>;
}

const ProductContext = createContext<ProductContextType>({
  products: [],
  loading: true,
  addProduct: async () => ({}),
  updateProduct: async () => ({}),
  deleteProduct: async () => ({}),
  toggleAvailability: async () => ({}),
  refetch: async () => {},
});

function dbToProduct(row: Record<string, unknown>): Product {
  return {
    id: row.id as string,
    name: row.name as string,
    slug: row.slug as string,
    price: Number(row.price),
    originalPrice: Number(row.original_price || row.price),
    description: (row.description as string) || "",
    spiceLevel: (Number(row.spice_level) || 3) as 1 | 2 | 3 | 4 | 5,
    image: (row.image as string) || "/images/generated/product-chicken.png",
    tag: (row.tag as string) || undefined,
    available: Boolean(row.available),
  };
}

export function ProductProvider({ children }: { children: ReactNode }) {
  const [products, setProducts] = useState<Product[]>(defaultProducts);
  const [loading, setLoading] = useState(true);
  const { getAuthHeaders } = useAuth();

  const fetchProducts = useCallback(async () => {
    try {
      const res = await fetch("/api/admin/products");
      if (res.ok) {
        const json = await res.json();
        if (json.products && json.products.length > 0) {
          setProducts(json.products.map(dbToProduct));
          setLoading(false);
          return;
        }
      }
    } catch {
      // ignore
    }

    setProducts(defaultProducts);
    setLoading(false);
  }, []);

  useEffect(() => {
    fetchProducts();
  }, [fetchProducts]);

  const addProduct = useCallback(
    async (product: Product) => {
      // H2 fix: Mutations must go exclusively through verified server API routes with auth header.
      // Removed all direct client-side database inserts.
      try {
        const authHeaders = await getAuthHeaders();
        const res = await fetch("/api/admin/products", {
          method: "POST",
          headers: {
            "Content-Type": "application/json",
            ...authHeaders,
          },
          body: JSON.stringify(product),
        });

        const json = await res.json();
        if (res.ok && json.success) {
          setProducts((prev) => [...prev, json.product ? dbToProduct(json.product) : product]);
          return {};
        }
        return { error: json.error || "Failed to add product" };
      } catch (err: unknown) {
        const msg = err instanceof Error ? err.message : "Network error adding product";
        return { error: msg };
      }
    },
    [getAuthHeaders]
  );

  const updateProduct = useCallback(
    async (id: string, updates: Partial<Product>) => {
      // H2 fix: Mutations go through authenticated server API only
      try {
        const authHeaders = await getAuthHeaders();
        const res = await fetch("/api/admin/products", {
          method: "PATCH",
          headers: {
            "Content-Type": "application/json",
            ...authHeaders,
          },
          body: JSON.stringify({ id, ...updates }),
        });

        const json = await res.json();
        if (res.ok && json.success) {
          setProducts((prev) =>
            prev.map((p) => (p.id === id ? { ...p, ...updates } : p))
          );
          return {};
        }
        return { error: json.error || "Failed to update product" };
      } catch (err: unknown) {
        const msg = err instanceof Error ? err.message : "Network error updating product";
        return { error: msg };
      }
    },
    [getAuthHeaders]
  );

  const deleteProduct = useCallback(
    async (id: string) => {
      // H2 fix: Mutations go through authenticated server API only
      try {
        const authHeaders = await getAuthHeaders();
        const res = await fetch(`/api/admin/products?id=${encodeURIComponent(id)}`, {
          method: "DELETE",
          headers: authHeaders,
        });

        const json = await res.json();
        if (res.ok && json.success) {
          setProducts((prev) => prev.filter((p) => p.id !== id));
          return {};
        }
        return { error: json.error || "Failed to delete product" };
      } catch (err: unknown) {
        const msg = err instanceof Error ? err.message : "Network error deleting product";
        return { error: msg };
      }
    },
    [getAuthHeaders]
  );

  const toggleAvailability = useCallback(
    async (id: string) => {
      const product = products.find((p) => p.id === id);
      if (!product) return { error: "Product not found" };
      const newAvailable = !product.available;

      return updateProduct(id, { available: newAvailable });
    },
    [products, updateProduct]
  );

  return (
    <ProductContext.Provider
      value={{
        products,
        loading,
        addProduct,
        updateProduct,
        deleteProduct,
        toggleAvailability,
        refetch: fetchProducts,
      }}
    >
      {children}
    </ProductContext.Provider>
  );
}

export function useProducts() {
  return useContext(ProductContext);
}
