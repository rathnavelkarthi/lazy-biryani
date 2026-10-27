import { NextResponse } from "next/server";
import { inquiryOrderStatus } from "@/lib/smartgateway";
import { supabaseAdmin } from "@/lib/supabase-admin";

/**
 * Order Status Inquiry API (dual inquiry - mandatory per HDFC Security Audit).
 *
 * GET /api/payment/smartgateway/order-status?orderId=LBXXXX
 *
 * In production mode this proxies the HDFC SmartGateway Status API
 * (GET {base}/orders/{order_id}) so the merchant can verify the true
 * order status from the bank before fulfilling.
 *
 * In test mode it returns the status stored in our own database,
 * shaped like the bank's sample status response for verification.
 */
export async function GET(request: Request) {
  try {
    const { searchParams } = new URL(request.url);
    const orderId = searchParams.get("orderId");
    const customerId = searchParams.get("customerId") || undefined;

    if (!orderId) {
      return NextResponse.json({ error: "orderId query parameter is required" }, { status: 400 });
    }

    const isTestMode = process.env.NEXT_PUBLIC_SMARTGATEWAY_TEST_MODE !== "false";

    if (isTestMode) {
      // Test mode: read from our database, shaped like the bank's sample status response.
      let data: Record<string, unknown> | null = null;
      try {
        const res = await supabaseAdmin
          .from("orders")
          .select("*")
          .eq("id", orderId)
          .maybeSingle();
        data = res.data as Record<string, unknown> | null;
      } catch (e) {
        console.warn("Supabase fetch fallback in test mode:", e);
      }

      const isPaid = (data?.payment_status as string) === "paid";
      const isFailed = (data?.payment_status as string) === "failed";
      const amount = data ? Number(data.total) : 349.0;
      const createdAt = (data?.created_at as string) || new Date().toISOString();
      const txnId = (data?.payment_id as string) || (isFailed ? `HDFC_FAILED_${Date.now()}` : `HDFC_TXN_${Date.now()}`);

      const status = isPaid ? "CHARGED" : isFailed ? "FAILED" : "NEW";
      const statusId = isPaid ? 21 : isFailed ? 22 : 10;
      const respCode = isPaid ? "SUCCESS" : isFailed ? "FAILURE" : "PENDING";
      const respMessage = isPaid
        ? "Transaction Successful / Approved"
        : isFailed
        ? "Transaction Failed / Declined (Not Charged)"
        : "Transaction Pending / Awaiting Payment";

      return NextResponse.json({
        id: `orde_${orderId.toLowerCase()}`,
        order_id: orderId,
        merchant_id: process.env.SMARTGATEWAY_MERCHANT_ID || "SG5441",
        status,
        status_id: statusId,
        amount: amount,
        amount_charged: isPaid ? amount : 0,
        currency: "INR",
        date_created: createdAt,
        customer_id: data?.user_id || "cust_lazy_9876",
        customer_email: "orders@lazybiryani.in",
        customer_phone: "9876543210",
        txn_id: txnId,
        payment_method_type: "UPI",
        payment_method: "UPI",
        payment_gateway_response: {
          resp_code: respCode,
          rrn: `3245${Math.floor(10000000 + Math.random() * 90000000)}`,
          epg_txn_id: txnId,
          auth_id_code: isPaid ? "123456" : "",
          txn_id: txnId,
          resp_message: respMessage,
        },
      });
    }

    // Production mode: real dual inquiry against HDFC SmartGateway.
    const inquiry = await inquiryOrderStatus(orderId, customerId);
    if (!inquiry.ok || !inquiry.status) {
      return NextResponse.json(
        {
          status: "error",
          error_code: "status_inquiry_failed",
          error_message: inquiry.error || "Status inquiry failed",
        },
        { status: 502 }
      );
    }
    return NextResponse.json(inquiry.status);
  } catch (err: unknown) {
    const errorMessage = err instanceof Error ? err.message : "Status inquiry failed";
    return NextResponse.json({ error: errorMessage }, { status: 500 });
  }
}
