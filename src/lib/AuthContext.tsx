"use client";

import {
  createContext,
  useContext,
  useState,
  useEffect,
  type ReactNode,
} from "react";
import { supabase } from "./supabase";
import type { User as SupabaseUser } from "@supabase/supabase-js";

export type UserRole = "admin" | "user";

export interface AuthUser {
  id: string;
  email: string;
  name: string;
  role: UserRole;
}

interface AuthContextType {
  user: AuthUser | null;
  loading: boolean;
  login: (email: string, password: string) => Promise<{ error?: string; user?: AuthUser }>;
  signup: (email: string, password: string, name: string) => Promise<{ error?: string; user?: AuthUser }>;
  logout: () => Promise<void>;
  resetPassword: (email: string) => Promise<{ error?: string }>;
  updatePassword: (password: string) => Promise<{ error?: string }>;
  getAccessToken: () => Promise<string | null>;
  getAuthHeaders: () => Promise<Record<string, string>>;
}

const AuthContext = createContext<AuthContextType>({
  user: null,
  loading: true,
  login: async () => ({}),
  signup: async () => ({}),
  logout: async () => {},
  resetPassword: async () => ({}),
  updatePassword: async () => ({}),
  getAccessToken: async () => null,
  getAuthHeaders: async () => ({}),
});

/**
 * Fetch profile from database.
 * H3 & M3 fix: Role is determined EXCLUSIVELY by the profiles table in Supabase.
 * Never trust email substrings or user-supplied metadata. Default to 'user'.
 */
async function fetchProfile(supabaseUser: SupabaseUser): Promise<AuthUser> {
  let role: UserRole = "user";
  let name = (supabaseUser.user_metadata?.name as string) || supabaseUser.email?.split("@")[0] || "User";

  try {
    const { data, error } = await supabase
      .from("profiles")
      .select("name, role")
      .eq("id", supabaseUser.id)
      .maybeSingle();

    if (!error && data) {
      if (data.role === "admin") {
        role = "admin";
      }
      if (data.name) {
        name = data.name;
      }
    }
  } catch {
    // Keep safe default 'user'
  }

  return {
    id: supabaseUser.id,
    email: supabaseUser.email ?? "",
    name,
    role,
  };
}

export function AuthProvider({ children }: { children: ReactNode }) {
  const [user, setUser] = useState<AuthUser | null>(null);
  const [loading, setLoading] = useState(true);

  const getAccessToken = async (): Promise<string | null> => {
    try {
      const { data: { session } } = await supabase.auth.getSession();
      return session?.access_token || null;
    } catch {
      return null;
    }
  };

  const getAuthHeaders = async (): Promise<Record<string, string>> => {
    const token = await getAccessToken();
    if (!token) return {};
    return { Authorization: `Bearer ${token}` };
  };

  useEffect(() => {
    // M3 fix: Never trust unverified user/role saved in browser localStorage.
    // Verify session directly with Supabase on every load.
    supabase.auth
      .getSession()
      .then(async ({ data: { session } }) => {
        if (session?.user) {
          const profile = await fetchProfile(session.user);
          setUser(profile);
        } else {
          setUser(null);
        }
        setLoading(false);
      })
      .catch(() => {
        setUser(null);
        setLoading(false);
      });

    // Listen for auth state changes
    const {
      data: { subscription },
    } = supabase.auth.onAuthStateChange(async (event, session) => {
      if (event === "SIGNED_OUT" || !session?.user) {
        setUser(null);
      } else if (session?.user) {
        const profile = await fetchProfile(session.user);
        setUser(profile);
      }
    });

    return () => subscription.unsubscribe();
  }, []);

  const login = async (email: string, password: string) => {
    // C1 fix: Deleted all hard-coded mock credentials and client-side bypasses.
    // Every login must authenticate against Supabase Auth.
    try {
      const authPromise = supabase.auth.signInWithPassword({ email, password });
      const timeoutPromise = new Promise<{ data: { user: null }; error: { message: string } }>((_, reject) =>
        setTimeout(() => reject(new Error("Authentication request timed out. Please try again.")), 8000)
      );

      const { data, error } = await Promise.race([authPromise, timeoutPromise]);

      if (error) {
        return { error: error.message };
      }

      if (data?.user) {
        const profile = await fetchProfile(data.user);
        setUser(profile);
        return { user: profile };
      }
    } catch (err: unknown) {
      const msg = err instanceof Error ? err.message : "Sign-in failed";
      return { error: msg };
    }

    return { error: "Login failed. Please check your credentials." };
  };

  const signup = async (email: string, password: string, name: string) => {
    // H3 fix: Do not pass role in user metadata; role defaults strictly to 'user' in DB
    const { data, error } = await supabase.auth.signUp({
      email,
      password,
      options: {
        data: { name },
      },
    });

    if (error) {
      return { error: error.message };
    }

    if (data.user) {
      await new Promise((r) => setTimeout(r, 400));
      const profile = await fetchProfile(data.user);
      if (profile) {
        setUser(profile);
        return { user: profile };
      }
    }

    return { error: "Signup completed. Please check your email to verify your account." };
  };

  const logout = async () => {
    await supabase.auth.signOut().catch(() => {});
    setUser(null);
  };

  const resetPassword = async (email: string) => {
    const { error } = await supabase.auth.resetPasswordForEmail(email, {
      redirectTo: `${window.location.origin}/reset-password`,
    });
    if (error) return { error: error.message };
    return {};
  };

  const updatePassword = async (password: string) => {
    const { error } = await supabase.auth.updateUser({ password });
    if (error) return { error: error.message };
    return {};
  };

  return (
    <AuthContext.Provider
      value={{
        user,
        loading,
        login,
        signup,
        logout,
        resetPassword,
        updatePassword,
        getAccessToken,
        getAuthHeaders,
      }}
    >
      {children}
    </AuthContext.Provider>
  );
}

export function useAuth() {
  return useContext(AuthContext);
}
