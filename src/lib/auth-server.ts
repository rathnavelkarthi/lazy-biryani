import { NextResponse } from "next/server";
import { supabaseAdmin } from "@/lib/supabase-admin";
import type { User as SupabaseUser } from "@supabase/supabase-js";

export interface AuthenticatedProfile {
  id: string;
  email: string;
  name: string;
  role: "admin" | "user";
}

export interface AuthResult {
  user: SupabaseUser;
  profile: AuthenticatedProfile;
}

/**
 * Extracts the Bearer token from the incoming request's Authorization header
 * or common Supabase access token cookies.
 */
export function extractAuthToken(request: Request): string | null {
  const authHeader = request.headers.get("authorization") || request.headers.get("Authorization");
  if (authHeader && authHeader.toLowerCase().startsWith("bearer ")) {
    return authHeader.slice(7).trim();
  }

  // Fallback to cookie check if available
  const cookieHeader = request.headers.get("cookie");
  if (cookieHeader) {
    const cookies = Object.fromEntries(
      cookieHeader.split(";").map((c) => {
        const [k, ...v] = c.trim().split("=");
        return [k, decodeURIComponent(v.join("="))];
      })
    );

    if (cookies["sb-access-token"]) {
      return cookies["sb-access-token"];
    }

    // Check project-specific cookie pattern
    const projectCookieKey = Object.keys(cookies).find(
      (k) => k.startsWith("sb-") && k.endsWith("-auth-token")
    );
    if (projectCookieKey) {
      try {
        const parsed = JSON.parse(cookies[projectCookieKey]);
        if (Array.isArray(parsed) && parsed[0]) return parsed[0];
        if (parsed.access_token) return parsed.access_token;
      } catch {
        // ignore cookie parse error
      }
    }
  }

  return null;
}

/**
 * Validates the caller's session token and retrieves their verified database profile.
 * Server-side verified via Supabase Admin (Service Role) - NEVER trusts client input.
 */
export async function getAuthenticatedUser(request: Request): Promise<AuthResult | null> {
  const token = extractAuthToken(request);
  if (!token) return null;

  try {
    const { data: { user }, error: authError } = await supabaseAdmin.auth.getUser(token);
    if (authError || !user) return null;

    // Verify role directly from profiles table
    const { data: profileData } = await supabaseAdmin
      .from("profiles")
      .select("id, name, email, role")
      .eq("id", user.id)
      .maybeSingle();

    const role = profileData?.role === "admin" ? "admin" : "user";
    const name = profileData?.name || (user.user_metadata?.name as string) || user.email?.split("@")[0] || "User";

    return {
      user,
      profile: {
        id: user.id,
        email: user.email || profileData?.email || "",
        name,
        role,
      },
    };
  } catch {
    return null;
  }
}

/**
 * Enforces that the caller is logged in.
 * Returns AuthResult or a 401 Unauthorized NextResponse.
 */
export async function requireAuth(
  request: Request
): Promise<AuthResult | NextResponse> {
  const result = await getAuthenticatedUser(request);
  if (!result) {
    return NextResponse.json(
      { error: "Authentication required. Please sign in to access this resource." },
      { status: 401 }
    );
  }
  return result;
}

/**
 * Enforces that the caller is logged in AND has the verified 'admin' role in the database.
 * Returns AuthResult or 401/403 NextResponse.
 */
export async function requireAdmin(
  request: Request
): Promise<AuthResult | NextResponse> {
  const result = await getAuthenticatedUser(request);
  if (!result) {
    return NextResponse.json(
      { error: "Authentication required. Admin access denied." },
      { status: 401 }
    );
  }

  if (result.profile.role !== "admin") {
    return NextResponse.json(
      { error: "Forbidden. Administrative privileges are required." },
      { status: 403 }
    );
  }

  return result;
}
