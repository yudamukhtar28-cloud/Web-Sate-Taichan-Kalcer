-- ====================================================
-- SETUP DATABASE UTUH - SATE TAICHAN KALCER
-- Jalankan seluruh file ini di SQL Editor Supabase
-- ====================================================

-- 1. Enable UUID Extension
CREATE EXTENSION IF NOT EXISTS "uuid-ossp";

-- 2. Trigger Function untuk update otomatis updated_at
CREATE OR REPLACE FUNCTION update_updated_at_column()
RETURNS TRIGGER AS $$
BEGIN
    NEW.updated_at = NOW();
    RETURN NEW;
END;
$$ language 'plpgsql';

-- ====================================================
-- TABEL 1: USERS
-- ====================================================
CREATE TABLE IF NOT EXISTS users (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    username VARCHAR(50) NOT NULL UNIQUE,
    password_hash VARCHAR(255) NOT NULL,
    full_name VARCHAR(100) NOT NULL,
    created_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    updated_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

CREATE INDEX IF NOT EXISTS idx_users_username ON users(username);

DROP TRIGGER IF EXISTS trigger_update_users_updated_at ON users;
CREATE TRIGGER trigger_update_users_updated_at
    BEFORE UPDATE ON users
    FOR EACH ROW
    EXECUTE FUNCTION update_updated_at_column();

-- ====================================================
-- TABEL 2: PRODUCTS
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

CREATE INDEX IF NOT EXISTS idx_products_name ON products(product_name);

DROP TRIGGER IF EXISTS trigger_update_products_updated_at ON products;
CREATE TRIGGER trigger_update_products_updated_at
    BEFORE UPDATE ON products
    FOR EACH ROW
    EXECUTE FUNCTION update_updated_at_column();

-- ====================================================
-- TABEL 3: STOCK_LOG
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

CREATE INDEX IF NOT EXISTS idx_stock_log_product ON stock_log(product_id);
CREATE INDEX IF NOT EXISTS idx_stock_log_user ON stock_log(user_id);
CREATE INDEX IF NOT EXISTS idx_stock_log_created_at ON stock_log(created_at);

-- ====================================================
-- TABEL 4: WASTE
-- ====================================================
CREATE TABLE IF NOT EXISTS waste (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    product_id UUID NOT NULL REFERENCES products(id) ON DELETE CASCADE,
    user_id UUID NOT NULL REFERENCES users(id) ON DELETE RESTRICT,
    quantity NUMERIC(10, 2) NOT NULL CONSTRAINT chk_waste_qty_positive CHECK (quantity > 0),
    reason TEXT NOT NULL,
    created_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

CREATE INDEX IF NOT EXISTS idx_waste_product ON waste(product_id);
CREATE INDEX IF NOT EXISTS idx_waste_user ON waste(user_id);
CREATE INDEX IF NOT EXISTS idx_waste_created_at ON waste(created_at);

-- ====================================================
-- TABEL 5: RECIPES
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

DROP TRIGGER IF EXISTS trigger_update_recipes_updated_at ON recipes;
CREATE TRIGGER trigger_update_recipes_updated_at
    BEFORE UPDATE ON recipes
    FOR EACH ROW
    EXECUTE FUNCTION update_updated_at_column();

-- ====================================================
-- SEED DATA AWAL (ADMIN & PRODUK & RESEP)
-- ====================================================

-- 1. Insert User Admin Utama (Username: admin | Password: admin123)
INSERT INTO users (username, password_hash, full_name)
VALUES ('admin', '$2b$12$wjM/N4B2Y11U3ooncLVZle2vjlSURhVJr.NOH8gJ.KpdLHv8arRbK', 'Admin Taichan')
ON CONFLICT (username) DO NOTHING;

-- 2. Insert Data Produk Awal
INSERT INTO products (product_name, category, stock, unit, minimum_stock) VALUES
('Ayam Dada Fillet', 'Bahan Baku', 15.50, 'kg', 5.00),
('Ayam Paha Fillet', 'Bahan Baku', 12.00, 'kg', 5.00),
('Kulit Ayam', 'Bahan Baku', 8.00, 'kg', 3.00),
('Cabai Rawit Merah', 'Bumbu', 4.50, 'kg', 2.00),
('Bawang Putih', 'Bumbu', 1.50, 'kg', 2.00),
('Minyak Goreng', 'Bahan Baku', 10.00, 'L', 3.00),
('Jeruk Limau', 'Pelengkap', 150.00, 'pcs', 50.00),
('Lontong', 'Pelengkap', 15.00, 'pcs', 20.00),
('Sate Taichan Dada (Tusuk)', 'Produk Jadi', 350.00, 'tusuk', 100.00)
ON CONFLICT (product_name) DO NOTHING;

-- 3. Insert Data Resep
INSERT INTO recipes (menu_name, ingredient_id, quantity, unit)
SELECT 'Sate Taichan Dada (1 Porsi / 10 Tusuk)', id, 0.1500, 'kg' FROM products WHERE product_name = 'Ayam Dada Fillet'
ON CONFLICT (menu_name, ingredient_id) DO NOTHING;

INSERT INTO recipes (menu_name, ingredient_id, quantity, unit)
SELECT 'Sate Taichan Dada (1 Porsi / 10 Tusuk)', id, 0.0200, 'kg' FROM products WHERE product_name = 'Cabai Rawit Merah'
ON CONFLICT (menu_name, ingredient_id) DO NOTHING;

INSERT INTO recipes (menu_name, ingredient_id, quantity, unit)
SELECT 'Sate Taichan Dada (1 Porsi / 10 Tusuk)', id, 0.0100, 'kg' FROM products WHERE product_name = 'Bawang Putih'
ON CONFLICT (menu_name, ingredient_id) DO NOTHING;

INSERT INTO recipes (menu_name, ingredient_id, quantity, unit)
SELECT 'Sate Taichan Dada (1 Porsi / 10 Tusuk)', id, 0.0150, 'L' FROM products WHERE product_name = 'Minyak Goreng'
ON CONFLICT (menu_name, ingredient_id) DO NOTHING;

INSERT INTO recipes (menu_name, ingredient_id, quantity, unit)
SELECT 'Sate Taichan Dada (1 Porsi / 10 Tusuk)', id, 1.0000, 'pcs' FROM products WHERE product_name = 'Jeruk Limau'
ON CONFLICT (menu_name, ingredient_id) DO NOTHING;

INSERT INTO recipes (menu_name, ingredient_id, quantity, unit)
SELECT 'Sate Taichan Dada (1 Porsi / 10 Tusuk)', id, 1.0000, 'pcs' FROM products WHERE product_name = 'Lontong'
ON CONFLICT (menu_name, ingredient_id) DO NOTHING;

INSERT INTO recipes (menu_name, ingredient_id, quantity, unit)
SELECT 'Sate Taichan Paha (1 Porsi / 10 Tusuk)', id, 0.1500, 'kg' FROM products WHERE product_name = 'Ayam Paha Fillet'
ON CONFLICT (menu_name, ingredient_id) DO NOTHING;

INSERT INTO recipes (menu_name, ingredient_id, quantity, unit)
SELECT 'Sate Taichan Paha (1 Porsi / 10 Tusuk)', id, 0.0200, 'kg' FROM products WHERE product_name = 'Cabai Rawit Merah'
ON CONFLICT (menu_name, ingredient_id) DO NOTHING;

INSERT INTO recipes (menu_name, ingredient_id, quantity, unit)
SELECT 'Sate Taichan Paha (1 Porsi / 10 Tusuk)', id, 0.0100, 'kg' FROM products WHERE product_name = 'Bawang Putih'
ON CONFLICT (menu_name, ingredient_id) DO NOTHING;

INSERT INTO recipes (menu_name, ingredient_id, quantity, unit)
SELECT 'Sate Taichan Kulit (1 Porsi / 10 Tusuk)', id, 0.1200, 'kg' FROM products WHERE product_name = 'Kulit Ayam'
ON CONFLICT (menu_name, ingredient_id) DO NOTHING;
