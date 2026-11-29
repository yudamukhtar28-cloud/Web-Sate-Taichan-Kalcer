import streamlit as st
import datetime
from database.connection import get_supabase_client

def format_iso_timestamp(iso_str):
    """
    Mengonversi ISO 8601 timestamp UTC dari database menjadi format lokal YYYY-MM-DD HH:MM:SS.
    """
    if not iso_str:
        return ""
    try:
        if iso_str.endswith('Z'):
            iso_str = iso_str[:-1] + '+00:00'
        dt = datetime.datetime.fromisoformat(iso_str)
        return dt.astimezone().strftime("%Y-%m-%d %H:%M:%S")
    except Exception:
        return iso_str.replace('T', ' ').split('.')[0]

def fetch_products():
    """
    Mengambil seluruh data produk secara real-time dari Supabase.
    """
    try:
        supabase = get_supabase_client()
        response = supabase.table("products").select("*").execute()
        
        # Pastikan data stock dan minimum_stock dikonversi ke tipe data float
        products = []
        for row in response.data:
            products.append({
                "id": row["id"],
                "product_name": row["product_name"],
                "category": row["category"],
                "stock": float(row["stock"]),
                "unit": row["unit"],
                "minimum_stock": float(row["minimum_stock"]),
                "image_url": row.get("image_url")
            })
        return products
    except Exception as e:
        raise RuntimeError(f"Gagal memuat produk dari database: {str(e)}")

def fetch_stock_logs():
    """
    Mengambil riwayat log stok beserta relasi nama produk dan nama admin dari Supabase.
    """
    try:
        supabase = get_supabase_client()
        response = supabase.table("stock_log").select("*, products(product_name, unit), users(full_name)").execute()
        
        formatted_logs = []
        for row in response.data:
            created_at_local = format_iso_timestamp(row["created_at"])
            prod_info = row.get("products") or {}
            formatted_logs.append({
                "id": row["id"],
                "created_at": created_at_local,
                "product_id": row["product_id"],
                "product_name": prod_info.get("product_name", "N/A"),
                "unit": prod_info.get("unit", ""),
                "activity": row["activity"],
                "quantity": float(row["quantity"]),
                "admin": row["users"]["full_name"] if row.get("users") else "Admin",
                "note": row["note"]
            })
        return formatted_logs
    except Exception as e:
        raise RuntimeError(f"Gagal memuat riwayat stok dari database: {str(e)}")

def fetch_waste_logs():
    """
    Mengambil data bahan terbuang (waste) beserta relasi nama produk dan nama admin dari Supabase.
    """
    try:
        supabase = get_supabase_client()
        response = supabase.table("waste").select("*, products(product_name), users(full_name)").execute()
        
        formatted_waste = []
        for row in response.data:
            created_at_local = format_iso_timestamp(row["created_at"])
            formatted_waste.append({
                "id": row["id"],
                "created_at": created_at_local,
                "product_id": row["product_id"],
                "product_name": row["products"]["product_name"] if row.get("products") else "N/A",
                "quantity": float(row["quantity"]),
                "reason": row["reason"],
                "admin": row["users"]["full_name"] if row.get("users") else "Admin"
            })
        return formatted_waste
    except Exception as e:
        raise RuntimeError(f"Gagal memuat log waste dari database: {str(e)}")

def fetch_recipes():
    """
    Mengambil data formulasi resep (Bill of Materials) dari Supabase.
    """
    try:
        supabase = get_supabase_client()
        response = supabase.table("recipes").select("*, products(product_name)").execute()
        
        recipes_by_menu = {}
        for row in response.data:
            menu = row["menu_name"]
            ing_name = row["products"]["product_name"] if row.get("products") else "Unknown"
            if menu not in recipes_by_menu:
                recipes_by_menu[menu] = {}
            recipes_by_menu[menu][ing_name] = {
                "quantity": float(row["quantity"]),
                "unit": row["unit"]
            }
        return recipes_by_menu
    except Exception as e:
        raise RuntimeError(f"Gagal memuat data resep dari database: {str(e)}")

def record_waste_db(product_id: str, user_id: str, quantity: float, reason: str, date_str: str = None) -> float:
    """
    Menyimpan transaksi waste ke tabel 'waste' & 'stock_log' di Supabase,
    serta mengurangi stok pada tabel 'products'.
    """
    try:
        supabase = get_supabase_client()
        
        # 1. Ambil stok produk saat ini
        prod_res = supabase.table("products").select("product_name, stock, unit").eq("id", product_id).execute()
        if not prod_res.data:
            raise ValueError("Produk tidak ditemukan di database.")
            
        prod = prod_res.data[0]
        current_stock = float(prod["stock"])
        
        if current_stock < quantity:
            raise ValueError(f"Kuantitas waste melebihi stok! Stok saat ini untuk {prod['product_name']} adalah {current_stock} {prod['unit']}.")
            
        new_stock = current_stock - quantity
        
        # 2. Update stok di tabel products
        upd_res = supabase.table("products").update({"stock": new_stock}).eq("id", product_id).execute()
        if not upd_res.data:
            raise RuntimeError("Gagal memperbarui stok produk di database.")
            
        # 3. Insert ke tabel waste
        waste_data = {
            "product_id": product_id,
            "user_id": user_id,
            "quantity": quantity,
            "reason": reason.strip()
        }
        if date_str:
            waste_data["created_at"] = date_str
            
        w_res = supabase.table("waste").insert(waste_data).execute()
        if not w_res.data:
            raise RuntimeError("Gagal mencatat transaksi waste di database.")
            
        # 4. Insert ke tabel stock_log
        log_data = {
            "product_id": product_id,
            "user_id": user_id,
            "activity": "WASTE",
            "quantity": quantity,
            "note": reason.strip()
        }
        if date_str:
            log_data["created_at"] = date_str
            
        l_res = supabase.table("stock_log").insert(log_data).execute()
        if not l_res.data:
            raise RuntimeError("Gagal mencatat log transaksi waste di stock_log.")
            
        return new_stock
    except Exception as e:
        if isinstance(e, (ValueError, RuntimeError)):
            raise e
        raise RuntimeError(f"Database error saat mencatat waste: {str(e)}")

