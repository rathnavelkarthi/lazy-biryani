import { NextResponse } from "next/server";
import { supabaseAdmin } from "@/lib/supabase-admin";
import { verifySmartGatewaySignature } from "@/lib/smartgateway";

export async function POST(request: Request) {
  try {
    const body = await request.json();
    const { order_id, status, payment_id, signature } = body;

    if (!order_id) {
      return NextResponse.json({ error: "Missing order_id" }, { status: 400 });
    }

    // C3 Action Item 2: Gateway webhooks are accepted only with a valid signature
    if (!signature || typeof signature !== "string" || signature.startsWith("test_sig_")) {
      return NextResponse.json({ error: "Missing or invalid webhook signature" }, { status: 401 });
    }

    const payloadParams: Record<string, string> = {
      order_id,
      status: status || "",
      payment_id: payment_id || "",
    };

    const isValid = verifySmartGatewaySignature(payloadParams, signature);
    if (!isValid) {
      return NextResponse.json({ error: "Webhook signature verification failed" }, { status: 401 });
    }

    const isCharged = status === "CHARGED" || status === "SUCCESS";
    const paymentStatus = isCharged ? "paid" : "failed";
    const orderStatus = isCharged ? "preparing" : "pending";

    await supabaseAdmin
      .from("orders")
      .update({
        payment_status: paymentStatus,
        payment_id: payment_id || `WEBHOOK_${Date.now()}`,
        status: orderStatus,
      })
      .eq("id", order_id);

    return NextResponse.json({ received: true, status: paymentStatus });
  } catch (err: unknown) {
    const errorMessage = err instanceof Error ? err.message : "Webhook processing error";
    return NextResponse.json({ error: errorMessage }, { status: 500 });
  }
}
