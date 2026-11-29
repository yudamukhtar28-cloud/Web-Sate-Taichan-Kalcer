import streamlit as st
import time
from services.auth_service import logout
from components.ui import inject_custom_css

def render_logout_page():
    # Jalankan proses logout (bersihkan session)
    logout()
    
    inject_custom_css()
    
    # Layout transisi logout elegan
    st.markdown("<div style='height: 4rem;'></div>", unsafe_allow_html=True)
    col1, col2, col3 = st.columns([1, 1.8, 1])
    with col2:
        with st.container(border=True):
            st.markdown("""
            <div style="text-align: center; padding: 1.5rem 1rem;">
                <div style="font-size: 3rem; margin-bottom: 0.75rem;">👋</div>
                <h2 style="color: #234735; font-weight: 800; margin-bottom: 0.5rem;">Sesi Telah Berakhir</h2>
                <p style="color: #5A6B60; font-size: 0.95rem; margin-bottom: 1.5rem;">
                    Anda telah keluar dari Sistem Inventaris Sate Taichan Kalcer dengan aman.
                </p>
                <div style="background-color: #EAEFE8; color: #234735; padding: 8px 16px; border-radius: 20px; font-size: 0.82rem; font-weight: 600; display: inline-flex; align-items: center; gap: 8px;">
                    <span>⏳</span> Mengalihkan kembali ke halaman login...
                </div>
            </div>
            """, unsafe_allow_html=True)
    
    # Tunggu sebentar lalu lakukan refresh halaman agar switch_page berjalan otomatis ke halaman login
    time.sleep(1.2)
    st.rerun()

if __name__ == "__main__":
    render_logout_page()
