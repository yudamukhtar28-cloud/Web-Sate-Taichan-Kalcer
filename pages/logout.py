import streamlit as st
import time
from services.auth_service import logout

def render_logout_page():
    # Jalankan proses logout
    logout()
    
    # Render tampilan logout sederhana dengan komponen Streamlit native
    st.title("👋 Keluar dari Sistem")
    st.info("Anda berhasil keluar. Mengalihkan ke halaman login...")
    
    # Tunggu sebentar lalu lakukan refresh halaman agar switch_page berjalan otomatis ke halaman login
    time.sleep(1.0)
    st.rerun()

if __name__ == "__main__":
    render_logout_page()
