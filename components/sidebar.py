import streamlit as st

def render_sidebar():
    """
    Menampilkan informasi kustom pada sidebar seperti logo,
    nama aplikasi, profil admin aktif, dan footer status sistem
    menggunakan komponen native Streamlit.
    """
    with st.sidebar:
        st.markdown("### 🍢 TAICHAN KALCER")
        st.caption("Management & Inventory System")
        st.divider()
        
        # Ringkasan profil pengguna jika sudah login
        if st.session_state.get("logged_in", False):
            username = st.session_state.get("username", "admin")
            full_name = st.session_state.get("full_name", "Admin Kalcer")
            st.markdown("**Pengguna Aktif**")
            st.info(f"👤 **{full_name}**\n\n@{username}")
            st.divider()

        st.caption("Sate Taichan Kalcer v1.0.0\n\n🟢 System Online")
