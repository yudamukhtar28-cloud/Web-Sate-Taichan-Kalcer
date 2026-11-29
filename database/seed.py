import sys
import os

# Menambahkan root folder ke python path agar bisa mengimpor modul
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from services.auth_service import hash_password
from database.connection import get_supabase_client

def generate_admin_sql(username, password, full_name):
    """
    Menghasilkan query SQL INSERT untuk memasukkan data admin secara manual di SQL Editor Supabase.
    """
    hashed = hash_password(password)
    sql = f"""
-- Jalankan query berikut di SQL Editor Supabase untuk membuat user admin pertama:
INSERT INTO users (username, password_hash, full_name)
VALUES ('{username}', '{hashed}', '{full_name}')
ON CONFLICT (username) DO NOTHING;

-- Seed Data Produk Awal:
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

-- Seed Data Resep (Bill of Materials):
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
"""
    return sql

def insert_admin_directly(username, password, full_name):
    """
    Memasukkan data admin pertama langsung ke database melalui client Supabase.
    """
    hashed = hash_password(password)
    try:
        supabase = get_supabase_client()
        data = {
            "username": username,
            "password_hash": hashed,
            "full_name": full_name
        }
        response = supabase.table("users").insert(data).execute()
        if response.data:
            print(f"🚀 User admin '{username}' berhasil ditambahkan ke database!")
        else:
            print("❌ Gagal memasukkan user admin.")
    except Exception as e:
        print(f"❌ Terjadi kesalahan: {e}")
        print("Pastikan Anda sudah mengonfigurasi file '.env' dengan benar.")

if __name__ == "__main__":
    print("=== SEEDER GENERATOR USER ADMIN - SATE TAICHAN KALCER ===")
    
    username = input("Masukkan username admin: ").strip()
    password = input("Masukkan password admin: ").strip()
    full_name = input("Masukkan nama lengkap admin: ").strip()
    
    if not username or not password or not full_name:
        print("❌ Semua field harus diisi.")
        sys.exit(1)
        
    print("\n--- OPSI 1: SQL INSERT (Untuk SQL Editor Supabase) ---")
    print(generate_admin_sql(username, password, full_name))
    
    print("\n--- OPSI 2: Eksekusi Langsung via API ---")
    confirm = input("Apakah Anda ingin memasukkan langsung ke Supabase melalui API? (y/n): ").strip().lower()
    if confirm == 'y':
        insert_admin_directly(username, password, full_name)
