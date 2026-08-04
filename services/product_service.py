import streamlit as st
import time
import uuid
from database.connection import get_supabase_client
from services.db_service import fetch_products

import base64

def get_products_list():
    """
    Mengambil daftar produk terdaftar. Mendukung mode demo maupun mode database riil.
    """
    is_demo = st.session_state.get("is_demo", True)
    if is_demo:
        return st.session_state.get("products", [])
    else:
        try:
            return fetch_products()
        except Exception as e:
            raise RuntimeError(f"Gagal mengambil daftar produk: {str(e)}")

def upload_product_image(uploaded_file) -> str:
    """
    Mengunggah berkas gambar produk ke Supabase Storage (bucket 'product-images')
    atau mengonversi ke data URI Base64 jika dalam mode demo / lokal.
    """
    if not uploaded_file:
        return None
        
    is_demo = st.session_state.get("is_demo", True)
    
    if not is_demo:
        try:
            supabase = get_supabase_client()
            file_bytes = uploaded_file.getvalue()
            file_ext = uploaded_file.name.split('.')[-1]
            file_path = f"products/{uuid.uuid4()}.{file_ext}"
            
            # Upload file ke Supabase Storage
            supabase.storage.from_("product-images").upload(file_path, file_bytes)
            
            # Ambil Public URL
            public_url = supabase.storage.from_("product-images").get_public_url(file_path)
            return public_url
        except Exception:
            # Fallback ke Data URI jika storage bucket belum dibuat di Supabase
            file_bytes = uploaded_file.getvalue()
            b64_str = base64.b64encode(file_bytes).decode('utf-8')
            mime = uploaded_file.type or "image/png"
            return f"data:{mime};base64,{b64_str}"
    else:
        file_bytes = uploaded_file.getvalue()
        b64_str = base64.b64encode(file_bytes).decode('utf-8')
        mime = uploaded_file.type or "image/png"
        return f"data:{mime};base64,{b64_str}"

def create_product(product_name: str, category: str, stock: float, unit: str, minimum_stock: float, image_url: str = None):
    """
    Membuat produk baru. Jika stock > 0, mencatatkan transaksi log INBOUND otomatis.
    """
    if not product_name.strip():
        raise ValueError("Nama produk wajib diisi.")
    if stock < 0:
        raise ValueError("Jumlah stok tidak boleh bernilai negatif.")
    if minimum_stock < 0:
        raise ValueError("Batas minimum stok tidak boleh bernilai negatif.")
        
    is_demo = st.session_state.get("is_demo", True)
    
    if is_demo:
        products = st.session_state.get("products", [])
        if any(p["product_name"].lower() == product_name.strip().lower() for p in products):
            raise ValueError(f"Produk dengan nama '{product_name}' sudah ada.")
            
        new_id = str(uuid.uuid4())
        new_prod = {
            "id": new_id,
            "product_name": product_name.strip(),
            "category": category,
            "stock": stock,
            "unit": unit.strip(),
            "minimum_stock": minimum_stock,
            "image_url": image_url
        }
        st.session_state["products"].append(new_prod)
        
        if stock > 0:
            new_log = {
                "id": str(uuid.uuid4()),
                "created_at": time.strftime("%Y-%m-%d %H:%M:%S"),
                "product_id": new_id,
                "product_name": product_name.strip(),
                "activity": "INBOUND",
                "quantity": stock,
                "admin": st.session_state.get("full_name", "Admin"),
                "note": "Inisialisasi stok awal produk baru"
            }
            st.session_state["stock_logs"].append(new_log)
    else:
        try:
            supabase = get_supabase_client()
            
            # Cek keunikan nama produk
            check_duplicate = supabase.table("products").select("id").eq("product_name", product_name.strip()).execute()
            if check_duplicate.data:
                raise ValueError(f"Produk dengan nama '{product_name}' sudah terdaftar di database.")
                
            # Insert product
            product_data = {
                "product_name": product_name.strip(),
                "category": category,
                "stock": stock,
                "unit": unit.strip(),
                "minimum_stock": minimum_stock,
                "image_url": image_url
            }
            response = supabase.table("products").insert(product_data).execute()
            
            if not response.data:
                raise RuntimeError("Gagal memasukkan data produk ke database.")
                
            new_prod_id = response.data[0]["id"]
            
            # Jika stock > 0, buat inisialisasi stock log
            if stock > 0:
                user_id = st.session_state.get("user_id")
                if not user_id:
                    raise RuntimeError("Sesi admin tidak valid. Sila log in ulang.")
                    
                log_data = {
                    "product_id": new_prod_id,
                    "user_id": user_id,
                    "activity": "INBOUND",
                    "quantity": stock,
                    "note": "Inisialisasi stok awal produk baru"
                }
                supabase.table("stock_log").insert(log_data).execute()
                
        except ValueError as ve:
            raise ve
        except Exception as e:
            raise RuntimeError(f"Database error saat membuat produk: {str(e)}")

def update_product(product_id: str, product_name: str, category: str, unit: str, minimum_stock: float, image_url: str = None):
    """
    Memperbarui detail produk terdaftar (nama, kategori, satuan, minimum stok, gambar).
    """
    if not product_name.strip():
        raise ValueError("Nama produk wajib diisi.")
    if minimum_stock < 0:
        raise ValueError("Batas minimum stok tidak boleh bernilai negatif.")
        
    is_demo = st.session_state.get("is_demo", True)
    
    if is_demo:
        products = st.session_state.get("products", [])
        idx = next((i for i, p in enumerate(products) if p["id"] == product_id), None)
        if idx is None:
            raise ValueError("Data produk tidak ditemukan di sistem.")
            
        # Cek duplikasi nama dengan produk lain
        if any(p["product_name"].lower() == product_name.strip().lower() and p["id"] != product_id for p in products):
            raise ValueError(f"Nama produk '{product_name}' sudah digunakan oleh produk lain.")
            
        st.session_state["products"][idx]["product_name"] = product_name.strip()
        st.session_state["products"][idx]["category"] = category
        st.session_state["products"][idx]["unit"] = unit.strip()
        st.session_state["products"][idx]["minimum_stock"] = minimum_stock
        if image_url is not None:
            st.session_state["products"][idx]["image_url"] = image_url
    else:
        try:
            supabase = get_supabase_client()
            
            # Cek keunikan nama produk selain dirinya sendiri
            check_duplicate = supabase.table("products").select("id").eq("product_name", product_name.strip()).neq("id", product_id).execute()
            if check_duplicate.data:
                raise ValueError(f"Nama produk '{product_name}' sudah digunakan oleh produk lain.")
                
            # Update product
            update_data = {
                "product_name": product_name.strip(),
                "category": category,
                "unit": unit.strip(),
                "minimum_stock": minimum_stock
            }
            if image_url is not None:
                update_data["image_url"] = image_url
                
            response = supabase.table("products").update(update_data).eq("id", product_id).execute()
            if not response.data:
                raise ValueError("Data produk tidak ditemukan di database atau gagal diperbarui.")
                
        except ValueError as ve:
            raise ve
        except Exception as e:
            raise RuntimeError(f"Database error saat memperbarui produk: {str(e)}")

def delete_product(product_id: str, product_name: str):
    """
    Menghapus produk dari sistem. Log terkait akan terhapus otomatis di database via cascade constraint.
    """
    is_demo = st.session_state.get("is_demo", True)
    
    if is_demo:
        products = st.session_state.get("products", [])
        st.session_state["products"] = [p for p in products if p["id"] != product_id]
        # Bersihkan log terkait di demo mode secara manual
        st.session_state["stock_logs"] = [log for log in st.session_state.get("stock_logs", []) if log["product_id"] != product_id]
        st.session_state["waste"] = [w for w in st.session_state.get("waste", []) if w["product_id"] != product_id]
    else:
        try:
            supabase = get_supabase_client()
            response = supabase.table("products").delete().eq("id", product_id).execute()
            if not response.data:
                raise ValueError("Data produk tidak ditemukan di database atau gagal dihapus.")
        except ValueError as ve:
            raise ve
        except Exception as e:
            raise RuntimeError(f"Database error saat menghapus produk: {str(e)}")

