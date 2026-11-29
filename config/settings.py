import streamlit as st
import datetime
import uuid

# Definisikan Konfigurasi Kategori Produk
CATEGORIES = ["Bahan Baku", "Produk Jadi", "Bumbu", "Pelengkap"]

# Resep Dummy untuk Kalkulator Produksi
# Kunci: Nama Menu Jadi
# Nilai: Kamus berisi bahan baku yang dibutuhkan per 1 porsi (10 tusuk)
DUMMY_RECIPES = {
    "Sate Taichan Dada (1 Porsi / 10 Tusuk)": {
        "Ayam Dada Fillet": {"quantity": 0.15, "unit": "kg"},
        "Cabai Rawit Merah": {"quantity": 0.02, "unit": "kg"},
        "Bawang Putih": {"quantity": 0.01, "unit": "kg"},
        "Minyak Goreng": {"quantity": 0.015, "unit": "L"},
        "Jeruk Limau": {"quantity": 1.0, "unit": "pcs"},
        "Lontong": {"quantity": 1.0, "unit": "pcs"}
    },
    "Sate Taichan Paha (1 Porsi / 10 Tusuk)": {
        "Ayam Paha Fillet": {"quantity": 0.15, "unit": "kg"},
        "Cabai Rawit Merah": {"quantity": 0.02, "unit": "kg"},
        "Bawang Putih": {"quantity": 0.01, "unit": "kg"},
        "Minyak Goreng": {"quantity": 0.015, "unit": "L"},
        "Jeruk Limau": {"quantity": 1.0, "unit": "pcs"},
        "Lontong": {"quantity": 1.0, "unit": "pcs"}
    },
    "Sate Taichan Kulit (1 Porsi / 10 Tusuk)": {
        "Kulit Ayam": {"quantity": 0.12, "unit": "kg"},
        "Cabai Rawit Merah": {"quantity": 0.02, "unit": "kg"},
        "Bawang Putih": {"quantity": 0.01, "unit": "kg"},
        "Minyak Goreng": {"quantity": 0.02, "unit": "L"},
        "Jeruk Limau": {"quantity": 1.0, "unit": "pcs"},
        "Lontong": {"quantity": 1.0, "unit": "pcs"}
    }
}

from database.connection import check_supabase_connection

def init_session_state():
    """
    Inisialisasi session state aplikasi.
    Memeriksa koneksi Supabase:
    - Jika Supabase terhubung: Aktifkan 🟢 Production Mode (is_demo = False)
    - Jika Supabase tidak terhubung: Aktifkan 🟡 Demo Mode (is_demo = True) dengan data simulasi
    """
    # 1. Cek Koneksi Supabase & Tentukan Mode Sistem
    if "is_demo" not in st.session_state:
        st.session_state["is_demo"] = not check_supabase_connection()

    # 2. Status Login & User Info
    if "logged_in" not in st.session_state:
        st.session_state["logged_in"] = False
    if "username" not in st.session_state:
        st.session_state["username"] = None
    if "full_name" not in st.session_state:
        st.session_state["full_name"] = None
    if "user_id" not in st.session_state:
        st.session_state["user_id"] = None
    if "last_activity" not in st.session_state:
        st.session_state["last_activity"] = None
    if "session_expired" not in st.session_state:
        st.session_state["session_expired"] = False

    # 3. Jika dalam Demo Mode dan state produk belum ada, inisialisasi data simulasi
    if st.session_state.get("is_demo", False):
        if "products" not in st.session_state:
            p_ids = [str(uuid.uuid4()) for _ in range(9)]
            st.session_state["products"] = [
                {"id": p_ids[0], "product_name": "Ayam Dada Fillet", "category": "Bahan Baku", "stock": 15.5, "unit": "kg", "minimum_stock": 5.0, "image_url": None},
                {"id": p_ids[1], "product_name": "Ayam Paha Fillet", "category": "Bahan Baku", "stock": 12.0, "unit": "kg", "minimum_stock": 5.0, "image_url": None},
                {"id": p_ids[2], "product_name": "Kulit Ayam", "category": "Bahan Baku", "stock": 8.0, "unit": "kg", "minimum_stock": 3.0, "image_url": None},
                {"id": p_ids[3], "product_name": "Cabai Rawit Merah", "category": "Bumbu", "stock": 4.5, "unit": "kg", "minimum_stock": 2.0, "image_url": None},
                {"id": p_ids[4], "product_name": "Bawang Putih", "category": "Bumbu", "stock": 1.5, "unit": "kg", "minimum_stock": 2.0, "image_url": None},
                {"id": p_ids[5], "product_name": "Minyak Goreng", "category": "Bahan Baku", "stock": 10.0, "unit": "L", "minimum_stock": 3.0, "image_url": None},
                {"id": p_ids[6], "product_name": "Jeruk Limau", "category": "Pelengkap", "stock": 150.0, "unit": "pcs", "minimum_stock": 50.0, "image_url": None},
                {"id": p_ids[7], "product_name": "Lontong", "category": "Pelengkap", "stock": 15.0, "unit": "pcs", "minimum_stock": 20.0, "image_url": None},
                {"id": p_ids[8], "product_name": "Sate Taichan Dada (Tusuk)", "category": "Produk Jadi", "stock": 350.0, "unit": "tusuk", "minimum_stock": 100.0, "image_url": None}
            ]

        if "stock_logs" not in st.session_state:
            prods = st.session_state.get("products", [])
            base_time = datetime.datetime.now()
            if prods:
                st.session_state["stock_logs"] = [
                    {
                        "id": str(uuid.uuid4()),
                        "created_at": (base_time - datetime.timedelta(days=3)).strftime("%Y-%m-%d %H:%M:%S"),
                        "product_id": prods[0]["id"],
                        "product_name": prods[0]["product_name"],
                        "activity": "INBOUND",
                        "quantity": 10.0,
                        "admin": "Admin Kalcer",
                        "note": "Restock dada fillet dari supplier utama"
                    },
                    {
                        "id": str(uuid.uuid4()),
                        "created_at": (base_time - datetime.timedelta(days=2)).strftime("%Y-%m-%d %H:%M:%S"),
                        "product_id": prods[0]["id"],
                        "product_name": prods[0]["product_name"],
                        "activity": "OUTBOUND",
                        "quantity": 5.0,
                        "admin": "Admin Kalcer",
                        "note": "Pengambilan dada fillet untuk produksi sate pagi"
                    },
                    {
                        "id": str(uuid.uuid4()),
                        "created_at": (base_time - datetime.timedelta(days=1)).strftime("%Y-%m-%d %H:%M:%S"),
                        "product_id": prods[3]["id"],
                        "product_name": prods[3]["product_name"],
                        "activity": "WASTE",
                        "quantity": 0.5,
                        "admin": "Admin Kalcer",
                        "note": "Cabai rawit busuk karena lembab"
                    }
                ]
            else:
                st.session_state["stock_logs"] = []

        if "waste" not in st.session_state:
            prods = st.session_state.get("products", [])
            base_time = datetime.datetime.now()
            if prods:
                st.session_state["waste"] = [
                    {
                        "id": str(uuid.uuid4()),
                        "created_at": (base_time - datetime.timedelta(days=1)).strftime("%Y-%m-%d %H:%M:%S"),
                        "product_id": prods[3]["id"],
                        "product_name": prods[3]["product_name"],
                        "quantity": 0.5,
                        "reason": "Cabai rawit busuk karena lembab",
                        "admin": "Admin Kalcer"
                    }
                ]
            else:
                st.session_state["waste"] = []

