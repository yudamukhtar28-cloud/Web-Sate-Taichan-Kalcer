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

    # Validasi ketersediaan credentials
    if not supabase_url or not supabase_key:
        raise ValueError(
            "Supabase credentials tidak ditemukan. "
            "Harap atur SUPABASE_URL dan SUPABASE_KEY pada file .env (lokal) "
            "atau pada Streamlit Cloud Secrets (produksi)."
        )

    return create_client(supabase_url, supabase_key)
