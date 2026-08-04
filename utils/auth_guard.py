import streamlit as st
from services.auth_service import check_session

def require_login():
    """
    Fungsi Guard untuk mengamankan halaman-halaman fitur di direktori 'pages/'.
    Memastikan admin sudah login dan session belum expired.
    Jika tidak valid, tampilkan warning/error dan hentikan rendering halaman.
    """
    # Inisialisasi state jika belum ada
    if "logged_in" not in st.session_state:
        st.session_state["logged_in"] = False

    # Jalankan validasi session
    is_valid = check_session()

    if not is_valid:
        # Redirect ke halaman login secara otomatis
        st.session_state["logged_in"] = False
        st.switch_page("pages/login.py")
