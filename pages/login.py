import streamlit as st
import time
from services.auth_service import login as supabase_login
from components.ui import inject_custom_css

def render_login_page():
    # Redirect otomatis ke Dashboard jika login berhasil / sudah masuk
    if st.session_state.get("logged_in", False):
        st.switch_page("pages/dashboard.py")
        st.stop()

    # Suntikkan CSS kustom
    inject_custom_css()

    # Buat layout kolom untuk menengahkan form login
    col1, col2, col3 = st.columns([1, 2, 1])

    with col2:
        st.title("🍢 TAICHAN KALCER")
        st.caption("Sistem Manajemen Stok & Inventaris")
        
        # Form Container dengan Streamlit native container
        with st.container(border=True):
            st.subheader("Log In Admin")
            
            # Tampilkan pesan sesi kadaluwarsa jika ada
            if st.session_state.get("session_expired", False):
                st.warning("⚠️ Sesi Anda telah berakhir karena tidak ada aktivitas (idle). Silakan masuk kembali.")
                st.session_state["session_expired"] = False

            # Input Fields
            username = st.text_input("Username", placeholder="Masukkan username Anda")
            password = st.text_input("Password", type="password", placeholder="Masukkan password Anda")
            
            # Tombol Submit
            submit_btn = st.button("Masuk ke Sistem", key="login_submit", use_container_width=True)
            
            if submit_btn:
                # Validasi input login
                if not username.strip() or not password.strip():
                    st.error("⚠️ Username dan Password wajib diisi.")
                # 1. Coba bypass akun demo terlebih dahulu untuk kemudahan pengujian
                elif username.strip() == "admin" and password.strip() == "admin":
                    st.session_state["logged_in"] = True
                    st.session_state["username"] = "admin"
                    st.session_state["full_name"] = "Admin Kalcer (Demo)"
                    st.session_state["last_activity"] = time.time()
                    st.session_state["login_time"] = time.strftime("%Y-%m-%d %H:%M:%S")
                    st.session_state["is_demo"] = True
                    st.session_state["session_expired"] = False
                    st.success("🎉 Berhasil masuk menggunakan Akun Demo!")
                    time.sleep(0.8)
                    st.rerun()
                else:
                    # 2. Coba menggunakan Supabase Auth Service
                    try:
                        res = supabase_login(username, password)
                        if res["success"]:
                            st.success(f"🎉 {res['message']}")
                            time.sleep(0.8)
                            st.rerun()
                        else:
                            st.error(res["message"])
                    except ValueError:
                        # Supabase credentials belum terkonfigurasi di .env
                        st.error("Gagal melakukan verifikasi ke database. Gunakan mode demo di bawah ini.")
                    except Exception as e:
                        st.error(f"Terjadi kesalahan: {str(e)}")

            st.divider()
            
            st.info("💡 Supabase belum terhubung? Gunakan tombol bypass di bawah ini untuk menguji seluruh fitur dengan data simulasi.")
            
            # Tombol Bypass Mode Demo
            demo_btn = st.button("Masuk dengan Mode Demo (Bypass)", key="demo_bypass", type="secondary", use_container_width=True)
            if demo_btn:
                st.session_state["logged_in"] = True
                st.session_state["username"] = "admin"
                st.session_state["full_name"] = "Admin Kalcer (Demo)"
                st.session_state["last_activity"] = time.time()
                st.session_state["login_time"] = time.strftime("%Y-%m-%d %H:%M:%S")
                st.session_state["is_demo"] = True
                st.session_state["session_expired"] = False
                st.success("🎉 Memasuki sistem dalam Mode Demo...")
                time.sleep(0.8)
                st.rerun()

        st.caption("Sate Taichan Kalcer © 2026 - Penulisan Ilmiah")

# Panggil fungsi render jika dijalankan secara langsung oleh Streamlit
if __name__ == "__main__":
    render_login_page()
