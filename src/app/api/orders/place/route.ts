import { NextResponse } from "next/server";
import { supabaseAdmin } from "@/lib/supabase-admin";
import { requireAuth } from "@/lib/auth-server";
import { generateOrderId, isValidOrderId } from "@/lib/order-id";
import { products as fallbackCatalog } from "@/lib/products";

interface InputItem {
  productId?: string;
  id?: string;
  quantity?: number;
}

export async function POST(request: Request) {
  // H1 fix: Get verified customer from authentication session, never trust request body user_id
  const auth = await requireAuth(request);
  if (auth instanceof NextResponse) {
    return auth;
  }

  try {
    const body = await request.json();
    const { items, address, payment_method, requestedOrderId } = body;

    if (!items || !Array.isArray(items) || items.length === 0) {
      return NextResponse.json({ error: "Order must contain at least one item." }, { status: 400 });
    }

    if (!address || typeof address !== "string" || address.trim().length === 0) {
      return NextResponse.json({ error: "Delivery address is required." }, { status: 400 });
    }

    // 1) Validate and recalculate order total exclusively from the database catalog (H1 fix)
    const productIds: string[] = [];
    const sanitizedQuantities = new Map<string, number>();

    for (const rawItem of items as InputItem[]) {
      const pid = rawItem.productId || rawItem.id;
      const qty = Math.max(1, Math.min(100, Math.floor(Number(rawItem.quantity) || 1)));

      if (!pid || typeof pid !== "string") {
        return NextResponse.json({ error: "Invalid item productId." }, { status: 400 });
      }

      productIds.push(pid);
      sanitizedQuantities.set(pid, (sanitizedQuantities.get(pid) || 0) + qty);
    }

    // Fetch authorized prices from products table
    const { data: dbProducts, error: dbError } = await supabaseAdmin
      .from("products")
      .select("id, name, price, available")
      .in("id", productIds);

    if (dbError) {
      return NextResponse.json({ error: "Failed to verify product prices." }, { status: 500 });
    }

    const priceMap = new Map<string, { name: string; price: number; available: boolean }>();
    if (dbProducts) {
      for (const p of dbProducts) {
        priceMap.set(p.id, {
          name: p.name,
          price: Number(p.price),
          available: p.available ?? true,
        });
      }
    }

    // Fallback to static catalog only if product not found in DB
    for (const pid of productIds) {
      if (!priceMap.has(pid)) {
        const fallback = fallbackCatalog.find((c) => c.id === pid);
        if (fallback) {
          priceMap.set(pid, {
            name: fallback.name,
            price: Number(fallback.price),
            available: fallback.available,
          });
        }
      }
    }

    let calculatedTotal = 0;
    const verifiedOrderItems: Array<{ productId: string; name: string; price: number; quantity: number }> = [];

    for (const [pid, qty] of sanitizedQuantities.entries()) {
      const prod = priceMap.get(pid);
      if (!prod) {
        return NextResponse.json(
          { error: `Product '${pid}' is invalid or no longer available.` },
          { status: 400 }
        );
      }

      if (!prod.available) {
        return NextResponse.json(
          { error: `Product '${prod.name}' is currently out of stock.` },
          { status: 400 }
        );
      }

      calculatedTotal += prod.price * qty;
      verifiedOrderItems.push({
        productId: pid,
        name: prod.name,
        price: prod.price,
        quantity: qty,
      });
    }

    // 2) Generate or validate order ID (server-controlled, non-sequential, <21 chars)
    let orderId = generateOrderId();
    if (requestedOrderId && typeof requestedOrderId === "string" && isValidOrderId(requestedOrderId)) {
      // Check if this ID already exists (prevent duplicate / overwrite)
      const { data: existing } = await supabaseAdmin
        .from("orders")
        .select("id")
        .eq("id", requestedOrderId)
        .maybeSingle();

      if (!existing) {
        orderId = requestedOrderId;
      }
    }

    // 3) Enforce status and payment status: Always create as 'pending' (H1 fix)
    // Client cannot mark order as 'paid'. Online payments verified via bank callback only.
    const selectedMethod = payment_method === "smartgateway" ? "smartgateway" : "cod";
    const paymentStatus = "pending";
    const orderStatus = "pending";

    // 4) Insert with verified server attributes (NEVER upsert - prevent tampering with other orders)
    const { data: createdOrder, error: insertError } = await supabaseAdmin
      .from("orders")
      .insert({
        id: orderId,
        user_id: auth.user.id,
        user_name: auth.profile.name,
        items: verifiedOrderItems,
        total: calculatedTotal,
        status: orderStatus,
        address: address.trim(),
        payment_method: selectedMethod,
        payment_status: paymentStatus,
        payment_id: null,
        gateway_order_id: null,
      })
      .select("*")
      .single();

    if (insertError) {
      return NextResponse.json({ error: insertError.message }, { status: 500 });
    }

    return NextResponse.json({
      success: true,
      order: createdOrder,
      orderId,
      total: calculatedTotal,
    });
  } catch (err: unknown) {
    const errorMessage = err instanceof Error ? err.message : "Failed to place order";
    return NextResponse.json({ error: errorMessage }, { status: 500 });
  }
}
