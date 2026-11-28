import streamlit as st

def render_sidebar():
    """
    Menampilkan visual kustom elegan pada sidebar:
    - Logo & Brand identity Sate Taichan Kalcer
    - Profil aktif Administrator dengan avatar glassmorphic
    """
    with st.sidebar:
        # Header Brand Identity
        st.markdown("""
        <div style="padding: 0.5rem 0 0.8rem 0;">
            <div style="display: flex; align-items: center; gap: 12px; margin-bottom: 6px;">
                <div style="width: 42px; height: 42px; border-radius: 10px; background: rgba(255, 255, 255, 0.12); display: flex; align-items: center; justify-content: center; font-size: 22px; border: 1px solid rgba(163, 184, 156, 0.3);">
                    🍢
                </div>
                <div>
                    <div style="font-size: 1.15rem; font-weight: 800; color: #FFFFFF; letter-spacing: -0.02em; line-height: 1.15;">TAICHAN KALCER</div>
                    <div style="font-size: 0.7rem; color: #A3B89C; font-weight: 600; text-transform: uppercase; letter-spacing: 0.08em; margin-top: 2px;">Kitchen Inventory System</div>
                </div>
            </div>
        </div>
        """, unsafe_allow_html=True)
        
        st.divider()
        
        # Ringkasan profil pengguna jika sudah login
        if st.session_state.get("logged_in", False):
            username = st.session_state.get("username", "admin")
            full_name = st.session_state.get("full_name", "Admin Kalcer")
            
            st.markdown(f"""
            <div style="background: rgba(255, 255, 255, 0.08); border: 1px solid rgba(255, 255, 255, 0.14); border-radius: 12px; padding: 0.8rem 0.95rem; margin: 0.25rem 0 0.75rem 0;">
                <div style="font-size: 0.68rem; color: #A3B89C; text-transform: uppercase; letter-spacing: 0.06em; font-weight: 700; margin-bottom: 6px;">Admin Bertugas</div>
                <div style="display: flex; align-items: center; gap: 10px;">
                    <div style="width: 34px; height: 34px; border-radius: 50%; background: #344E41; display: flex; align-items: center; justify-content: center; font-size: 15px; color: #FFFFFF; border: 1.5px solid #A3B89C; flex-shrink: 0;">
                        👤
                    </div>
                    <div style="overflow: hidden;">
                        <div style="font-size: 0.88rem; font-weight: 700; color: #FFFFFF; white-space: nowrap; text-overflow: ellipsis; overflow: hidden;">{full_name}</div>
                        <div style="font-size: 0.75rem; color: #D6E0D4;">@{username}</div>
                    </div>
                </div>
            </div>
            """, unsafe_allow_html=True)
            
            st.divider()