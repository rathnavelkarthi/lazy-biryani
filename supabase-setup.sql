-- ========================================
-- Lazy Biryani - Hardened Database Setup
-- Compliant with Security Audit 2026-10-18
-- ========================================

-- Products table
CREATE TABLE IF NOT EXISTS products (
  id TEXT PRIMARY KEY,
  name TEXT NOT NULL,
  slug TEXT UNIQUE NOT NULL,
  price INTEGER NOT NULL,
  original_price INTEGER NOT NULL,
  description TEXT NOT NULL,
  spice_level INTEGER NOT NULL CHECK (spice_level BETWEEN 1 AND 5),
  image TEXT NOT NULL,
  tag TEXT,
  available BOOLEAN NOT NULL DEFAULT true,
  created_at TIMESTAMPTZ DEFAULT now()
);

-- Profiles table (extends Supabase auth.users)
CREATE TABLE IF NOT EXISTS profiles (
  id UUID PRIMARY KEY REFERENCES auth.users(id) ON DELETE CASCADE,
  name TEXT NOT NULL,
  email TEXT NOT NULL,
  role TEXT NOT NULL DEFAULT 'user' CHECK (role IN ('admin', 'user')),
  created_at TIMESTAMPTZ DEFAULT now()
);

-- Orders table
CREATE TABLE IF NOT EXISTS orders (
  id TEXT PRIMARY KEY DEFAULT 'ORD-' || substr(md5(random()::text), 1, 8),
  user_id UUID REFERENCES profiles(id),
  user_name TEXT NOT NULL,
  items JSONB NOT NULL DEFAULT '[]',
  total INTEGER NOT NULL,
  status TEXT NOT NULL DEFAULT 'pending' CHECK (status IN ('pending', 'preparing', 'out_for_delivery', 'delivered', 'cancelled')),
  address TEXT NOT NULL,
  payment_method TEXT DEFAULT 'cod',
  payment_status TEXT DEFAULT 'pending' CHECK (payment_status IN ('pending', 'paid', 'failed')),
  payment_id TEXT,
  gateway_order_id TEXT,
  created_at TIMESTAMPTZ DEFAULT now()
);

-- Indexes for fast order lookups
CREATE INDEX IF NOT EXISTS idx_orders_user_id ON orders(user_id);
CREATE INDEX IF NOT EXISTS idx_orders_gateway_order_id ON orders(gateway_order_id);
CREATE INDEX IF NOT EXISTS idx_orders_payment_status ON orders(payment_status);

-- ========================================
-- Row Level Security (RLS) - Deny By Default
-- ========================================

ALTER TABLE products ENABLE ROW LEVEL SECURITY;
ALTER TABLE profiles ENABLE ROW LEVEL SECURITY;
ALTER TABLE orders ENABLE ROW LEVEL SECURITY;

-- 1) Products policies:
-- Anyone can read the menu; no inserts/updates/deletes from browser anon key
DROP POLICY IF EXISTS "products_public_read" ON products;
DROP POLICY IF EXISTS "products_service_write" ON products;

CREATE POLICY "products_read_all" ON products
  FOR SELECT USING (true);

-- 2) Profiles policies:
-- Users can read only their own profile
DROP POLICY IF EXISTS "profiles_read_own" ON profiles;
DROP POLICY IF EXISTS "profiles_insert_own" ON profiles;
DROP POLICY IF EXISTS "profiles_update_own" ON profiles;

CREATE POLICY "profiles_read_own" ON profiles
  FOR SELECT USING (auth.uid() = id);

-- Users can update only their own profile (name only; role privilege escalation prevented)
CREATE POLICY "profiles_update_own" ON profiles
  FOR UPDATE USING (auth.uid() = id)
  WITH CHECK (auth.uid() = id AND role = 'user');

-- 3) Orders policies:
-- Customers can read only their own orders
DROP POLICY IF EXISTS "orders_read_own" ON orders;
DROP POLICY IF EXISTS "orders_admin_read" ON orders;
DROP POLICY IF EXISTS "orders_insert_own" ON orders;
DROP POLICY IF EXISTS "orders_update_own" ON orders;
DROP POLICY IF EXISTS "orders_service_all" ON orders;

CREATE POLICY "orders_read_own" ON orders
  FOR SELECT USING (auth.uid() = user_id);

-- Admins can read all orders
CREATE POLICY "orders_admin_read" ON orders
  FOR SELECT USING (
    EXISTS (
      SELECT 1 FROM profiles
      WHERE profiles.id = auth.uid() AND profiles.role = 'admin'
    )
  );

-- H2 fix: No direct browser inserts, updates, or deletes on orders.
-- All writes are handled strictly server-side using the SUPABASE_SERVICE_ROLE_KEY via verified API endpoints.

-- ========================================
-- Seed products
-- ========================================

INSERT INTO products (id, name, slug, price, original_price, description, spice_level, image, tag, available)
VALUES
  ('chicken-dum-kit', 'Chicken Dum Biryani Kit', 'chicken-dum-kit', 89, 249,
   'The OG kit. Pre-marinated chicken, basmati rice pouch, saffron packet, and 18-spice masala blend. Just add water, dump in a rice cooker, and wait 15 mins.',
   3, '/images/generated/product-chicken.png', 'Bestseller', true),
  ('mutton-biryani-kit', 'Mutton Biryani Kit', 'mutton-biryani-kit', 129, 349,
   'Premium kit for the bold. Includes slow-braised mutton chunks, long-grain rice, smoky masala, and fried onion topping. Zero skill needed — just heat and eat.',
   4, '/images/generated/product-mutton.png', 'Premium', true),
  ('veg-biryani-kit', 'Veg Biryani Kit', 'veg-biryani-kit', 69, 199,
   'Plant-powered kit that slaps. Comes with paneer cubes, mixed veggie pack, basmati rice, and the same killer masala. Even non-veg friends will steal one.',
   2, '/images/generated/product-veg.png', 'Value Pick', true),
  ('egg-biryani-kit', 'Egg Biryani Kit', 'egg-biryani-kit', 79, 219,
   'The underdog kit. Includes pre-boiled egg pack, spiced rice mix, caramelized onion topping, and masala sachet. Easiest biryani you will ever make.',
   3, '/images/generated/product-egg.png', NULL, true)
ON CONFLICT (id) DO NOTHING;

-- ========================================
-- Secure User Profile Provisioning Trigger
-- H3 fix: Role is forced to 'user'. Never trust raw_user_meta_data role.
-- ========================================

CREATE OR REPLACE FUNCTION public.handle_new_user()
RETURNS TRIGGER AS $$
BEGIN
  INSERT INTO public.profiles (id, name, email, role)
  VALUES (
    NEW.id,
    COALESCE(NEW.raw_user_meta_data->>'name', split_part(NEW.email, '@', 1)),
    NEW.email,
    'user'
  );
  RETURN NEW;
END;
$$ LANGUAGE plpgsql SECURITY DEFINER;

DROP TRIGGER IF EXISTS on_auth_user_created ON auth.users;
CREATE TRIGGER on_auth_user_created
  AFTER INSERT ON auth.users
  FOR EACH ROW EXECUTE FUNCTION public.handle_new_user();
