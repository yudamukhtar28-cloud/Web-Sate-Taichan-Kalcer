import os
import streamlit as st
from supabase import create_client, Client
from dotenv import load_dotenv

# Membaca file .env jika berada dalam lingkungan pengembangan lokal
load_dotenv()

@st.cache_resource
def get_supabase_client() -> Client:
    """
    Inisialisasi dan mengembalikan instance client Supabase yang di-cache.
    Prioritas pembacaan konfigurasi:
    1. Streamlit Secrets (untuk deployment di Streamlit Cloud)
    2. Environment Variables / file .env (untuk pengembangan lokal)
    """
    # Coba mengambil dari Streamlit Secrets
    try:
        supabase_url = st.secrets["SUPABASE_URL"]
        supabase_key = st.secrets["SUPABASE_KEY"]
    except (KeyError, FileNotFoundError):
        # Jika st.secrets tidak ditemukan, ambil dari environment variables (.env)
        supabase_url = os.getenv("SUPABASE_URL")
        supabase_key = os.getenv("SUPABASE_KEY")

    # Validasi ketersediaan credentials dan placeholder
    if not supabase_url or not supabase_key or "your-project-id" in supabase_url:
        raise ValueError(
            "Supabase credentials tidak ditemukan atau masih berupa placeholder. "
            "Harap atur SUPABASE_URL dan SUPABASE_KEY pada file .env (lokal) "
            "atau pada Streamlit Cloud Secrets (produksi)."
        )

    return create_client(supabase_url, supabase_key)

def check_supabase_connection() -> bool:
    """
    Memeriksa apakah koneksi ke Supabase aktif dan credentials valid.
    Mengembalikan True jika terhubung ke Supabase (Production Mode),
    atau False jika tidak terhubung (Demo Mode).
    """
    try:
        supabase = get_supabase_client()
        # Lakukan ping ringan dengan query limit 1 ke tabel users atau health check
        response = supabase.table("users").select("id").limit(1).execute()
        return True
    except Exception:
        return False

