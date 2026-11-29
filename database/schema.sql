-- ====================================================
-- SCHEMA DATABASE: SISTEM INFORMASI STOK SATE TAICHAN
-- RDBMS: PostgreSQL (Supabase)
-- ====================================================

-- 1. Enable UUID Extension
CREATE EXTENSION IF NOT EXISTS "uuid-ossp";

-- 2. Trigger Function to Update 'updated_at' column
CREATE OR REPLACE FUNCTION update_updated_at_column()
RETURNS TRIGGER AS $$
BEGIN
    NEW.updated_at = NOW();
    RETURN NEW;
END;
$$ language 'plpgsql';

-- ====================================================
-- TABEL 1: USERS (Penyimpanan Admin tunggal/multi-admin)
-- ====================================================
CREATE TABLE IF NOT EXISTS users (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    username VARCHAR(50) NOT NULL UNIQUE,
    password_hash VARCHAR(255) NOT NULL,
    full_name VARCHAR(100) NOT NULL,
    created_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    updated_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

-- Index untuk mempercepat lookup username saat login
CREATE INDEX IF NOT EXISTS idx_users_username ON users(username);

-- Trigger untuk memperbarui updated_at di tabel users
CREATE TRIGGER trigger_update_users_updated_at
    BEFORE UPDATE ON users
    FOR EACH ROW
    EXECUTE FUNCTION update_updated_at_column();


-- ====================================================
-- TABEL 2: PRODUCTS (Penyimpanan Bahan Baku / Produk)
-- ====================================================
CREATE TABLE IF NOT EXISTS products (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    product_name VARCHAR(150) NOT NULL UNIQUE,
    category VARCHAR(50) NOT NULL,
    stock NUMERIC(10, 2) NOT NULL DEFAULT 0.00 CONSTRAINT chk_products_stock_positive CHECK (stock >= 0),
    unit VARCHAR(20) NOT NULL,
    minimum_stock NUMERIC(10, 2) NOT NULL DEFAULT 0.00 CONSTRAINT chk_products_min_stock_positive CHECK (minimum_stock >= 0),
    image_url TEXT,
    created_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    updated_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

-- Index untuk mempercepat pencarian nama produk
CREATE INDEX IF NOT EXISTS idx_products_name ON products(product_name);

-- Trigger untuk memperbarui updated_at di tabel products
CREATE TRIGGER trigger_update_products_updated_at
    BEFORE UPDATE ON products
    FOR EACH ROW
    EXECUTE FUNCTION update_updated_at_column();


-- ====================================================
-- TABEL 3: STOCK_LOG (Audit Trail Riwayat Stok)
-- ====================================================
CREATE TABLE IF NOT EXISTS stock_log (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    product_id UUID NOT NULL REFERENCES products(id) ON DELETE CASCADE,
    user_id UUID NOT NULL REFERENCES users(id) ON DELETE RESTRICT,
    activity VARCHAR(50) NOT NULL CONSTRAINT chk_stock_log_activity CHECK (activity IN ('INBOUND', 'OUTBOUND', 'WASTE')),
    quantity NUMERIC(10, 2) NOT NULL CONSTRAINT chk_stock_log_qty_positive CHECK (quantity > 0),
    note TEXT,
    created_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

-- Index untuk mempercepat pencarian log berdasarkan produk, user, dan tanggal filter
CREATE INDEX IF NOT EXISTS idx_stock_log_product ON stock_log(product_id);
CREATE INDEX IF NOT EXISTS idx_stock_log_user ON stock_log(user_id);
CREATE INDEX IF NOT EXISTS idx_stock_log_created_at ON stock_log(created_at);


-- ====================================================
-- TABEL 4: WASTE (Pencatatan Bahan Rusak/Terbuang)
-- ====================================================
CREATE TABLE IF NOT EXISTS waste (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    product_id UUID NOT NULL REFERENCES products(id) ON DELETE CASCADE,
    user_id UUID NOT NULL REFERENCES users(id) ON DELETE RESTRICT,
    quantity NUMERIC(10, 2) NOT NULL CONSTRAINT chk_waste_qty_positive CHECK (quantity > 0),
    reason TEXT NOT NULL,
    created_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

-- Index untuk analisis data waste per produk dan per rentang waktu
CREATE INDEX IF NOT EXISTS idx_waste_product ON waste(product_id);
CREATE INDEX IF NOT EXISTS idx_waste_user ON waste(user_id);
CREATE INDEX IF NOT EXISTS idx_waste_created_at ON waste(created_at);


-- ====================================================
-- TABEL 5: RECIPES (Formulasi / Bill of Materials Produksi)
-- ====================================================
CREATE TABLE IF NOT EXISTS recipes (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    menu_name VARCHAR(150) NOT NULL,
    ingredient_id UUID NOT NULL REFERENCES products(id) ON DELETE CASCADE,
    quantity NUMERIC(10, 4) NOT NULL CONSTRAINT chk_recipes_qty_positive CHECK (quantity > 0),
    unit VARCHAR(20) NOT NULL,
    created_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    updated_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    CONSTRAINT uq_recipes_menu_ingredient UNIQUE (menu_name, ingredient_id)
);

CREATE INDEX IF NOT EXISTS idx_recipes_menu ON recipes(menu_name);
CREATE INDEX IF NOT EXISTS idx_recipes_ingredient ON recipes(ingredient_id);

CREATE TRIGGER trigger_update_recipes_updated_at
    BEFORE UPDATE ON recipes
    FOR EACH ROW
    EXECUTE FUNCTION update_updated_at_column();

