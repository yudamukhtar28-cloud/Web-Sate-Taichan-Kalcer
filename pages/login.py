import streamlit as st
import time
from services.auth_service import login as supabase_login
from components.ui import inject_custom_css

def render_login_page():
    # Redirect otomatis ke Dashboard jika login berhasil / sudah masuk
    if st.session_state.get("logged_in", False):
        st.switch_page("pages/dashboard.py")
        st.stop()

    # Suntikkan CSS kustom design system
    inject_custom_css()

    # Styling tambahan spesifik untuk layout login premium
    st.markdown("""
        <style>
        .login-hero-container {
            background: linear-gradient(145deg, #234735 0%, #1a3628 60%, #152c20 100%);
            border-radius: 18px;
            padding: 2.5rem 2rem;
            color: #FFFFFF;
            height: 100%;
            display: flex;
            flex-direction: column;
            justify-content: space-between;
            box-shadow: 0 16px 36px -6px rgba(35, 71, 53, 0.25);
            border: 1px solid rgba(163, 184, 156, 0.22);
            position: relative;
            overflow: hidden;
        }

        .login-hero-container::before {
            content: "";
            position: absolute;
            top: -50px;
            right: -50px;
            width: 180px;
            height: 180px;
            border-radius: 50%;
            background: radial-gradient(circle, rgba(163, 184, 156, 0.15) 0%, transparent 70%);
            pointer-events: none;
        }

        .login-badge {
            display: inline-flex;
            align-items: center;
            gap: 6px;
            background: rgba(255, 255, 255, 0.12);
            color: #A3B89C;
            padding: 5px 12px;
            border-radius: 20px;
            font-size: 0.72rem;
            font-weight: 700;
            text-transform: uppercase;
            letter-spacing: 0.08em;
            border: 1px solid rgba(163, 184, 156, 0.3);
            margin-bottom: 1.25rem;
        }

        .login-hero-title {
            font-size: 2.1rem;
            font-weight: 800;
            color: #FFFFFF;
            letter-spacing: -0.02em;
            line-height: 1.15;
            margin: 0 0 0.5rem 0;
        }

        .login-hero-desc {
            font-size: 0.95rem;
            color: #D6E0D4;
            line-height: 1.5;
            margin-bottom: 2rem;
        }

        .login-feature-list {
            display: flex;
            flex-direction: column;
            gap: 1rem;
            margin-bottom: 2rem;
        }

        .login-feature-item {
            display: flex;
            align-items: flex-start;
            gap: 12px;
            background: rgba(255, 255, 255, 0.06);
            border: 1px solid rgba(255, 255, 255, 0.09);
            padding: 0.85rem 1rem;
            border-radius: 12px;
        }

        .login-feature-icon {
            font-size: 1.2rem;
            line-height: 1;
            margin-top: 2px;
        }

        .login-feature-title {
            font-size: 0.88rem;
            font-weight: 700;
            color: #FFFFFF;
            margin-bottom: 2px;
        }

        .login-feature-sub {
            font-size: 0.78rem;
            color: #B4C4B0;
            line-height: 1.35;
        }

        .login-quote {
            border-top: 1px solid rgba(255, 255, 255, 0.12);
            padding-top: 1.25rem;
            font-size: 0.82rem;
            color: #A3B89C;
            font-style: italic;
            display: flex;
            align-items: center;
            gap: 8px;
        }

        .login-form-card {
            background-color: #FFFFFF;
            border: 1px solid #E2E7DF;
            border-radius: 18px;
            padding: 2.5rem 2rem;
            box-shadow: 0 12px 36px -4px rgba(35, 71, 53, 0.08), 0 4px 12px -2px rgba(35, 71, 53, 0.03);
            display: flex;
            flex-direction: column;
            justify-content: center;
            height: 100%;
        }

        .login-form-badge {
            display: inline-flex;
            align-items: center;
            gap: 6px;
            background-color: #EAEFE8;
            color: #234735;
            padding: 4px 12px;
            border-radius: 20px;
            font-size: 0.72rem;
            font-weight: 700;
            text-transform: uppercase;
            letter-spacing: 0.06em;
            margin-bottom: 0.75rem;
            width: fit-content;
        }

        .login-form-title {
            font-size: 1.75rem;
            font-weight: 800;
            color: #234735;
            margin: 0 0 0.35rem 0;
            letter-spacing: -0.02em;
        }

        .login-form-subtitle {
            font-size: 0.9rem;
            color: #5A6B60;
            margin: 0 0 1.75rem 0;
            line-height: 1.45;
        }

        .login-footer-text {
            text-align: center;
            font-size: 0.78rem;
            color: #8D9D92;
            margin-top: 1.75rem;
        }
        </style>
    """, unsafe_allow_html=True)

    # Spasi vertikal agar tampilan pas di tengah layar
    st.markdown("<div style='height: 1.5rem;'></div>", unsafe_allow_html=True)

    # Layout dua kolom: Tasteful Kitchen-Inspired Hero (Kiri) dan Clean Form (Kanan)
    col_hero, col_form = st.columns([1.1, 1], gap="large")

    with col_hero:
        st.markdown("""
        <div class="login-hero-container">
            <div>
                <div class="login-badge">
                    <span>🍢</span> SATE TAICHAN KALCER
                </div>
                <h1 class="login-hero-title">Kitchen Inventory & Management</h1>
                <p class="login-hero-desc">
                    Sistem kendali persediaan bahan baku dapur modern. Dirancang untuk menjaga kesegaran bahan, ketepatan resep, dan efisiensi operasional harian.
                </p>
                <div class="login-feature-list">
                    <div class="login-feature-item">
                        <div class="login-feature-icon">🌿</div>
                        <div>
                            <div class="login-feature-title">Monitoring Stok Segar</div>
                            <div class="login-feature-sub">Pemantauan persediaan daging, cabai, dan bahan baku dengan batas aman otomatis.</div>
                        </div>
                    </div>
                    <div class="login-feature-item">
                        <div class="login-feature-icon">⚖️</div>
                        <div>
                            <div class="login-feature-title">Kalkulator Resep Presisi</div>
                            <div class="login-feature-sub">Estimasi akurat kebutuhan porsi sate berdasarkan Bill of Materials standar.</div>
                        </div>
                    </div>
                    <div class="login-feature-item">
                        <div class="login-feature-icon">📋</div>
                        <div>
                            <div class="login-feature-title">Audit Mutasi & Stock Log</div>
                            <div class="login-feature-sub">Pencatatan transparan transaksi masuk, keluar, dan penanganan waste.</div>
                        </div>
                    </div>
                </div>
            </div>
            <div class="login-quote">
                <span>🍃</span> "Bahan baku berkualitas, inventaris terkendali, rasa autentik terjaga."
            </div>
        </div>
        """, unsafe_allow_html=True)

    with col_form:
        st.markdown("""
        <div class="login-form-badge">
            <span>🔐</span> PORTAL ADMINISTRATOR
        </div>
        <h2 class="login-form-title">Masuk ke Sistem</h2>
        <p class="login-form-subtitle">
            Masukkan kredensial akun administrator Anda untuk mengakses dashboard manajemen inventaris.
        </p>
        """, unsafe_allow_html=True)

        is_demo = st.session_state.get("is_demo", False)

        # Form Container
        with st.container(border=True):
            # Tampilkan pesan sesi kadaluwarsa jika ada
            if st.session_state.get("session_expired", False):
                st.warning("⚠️ Sesi Anda telah berakhir karena tidak ada aktivitas (idle). Silakan masuk kembali.")
                st.session_state["session_expired"] = False

            # Input Fields
            username = st.text_input("Username", placeholder="Masukkan username Anda")
            password = st.text_input("Password", type="password", placeholder="Masukkan password Anda")
            
            # Jarak sebelum tombol
            st.markdown("<div style='height: 0.5rem;'></div>", unsafe_allow_html=True)

            # Tombol Submit
            submit_btn = st.button("Masuk ke Sistem", key="login_submit", use_container_width=True)
            
            if submit_btn:
                # Validasi input login
                if not username.strip() or not password.strip():
                    st.error("⚠️ Username dan Password wajib diisi.")
                else:
                    if not is_demo:
                        # Production Mode: Verifikasi ke tabel users di Supabase via Bcrypt
                        try:
                            res = supabase_login(username, password)
                            if res["success"]:
                                st.success(f"🎉 {res['message']}")
                                time.sleep(0.8)
                                st.rerun()
                            else:
                                st.error(res["message"])
                        except Exception as e:
                            st.error(f"⚠️ Terjadi kesalahan koneksi database: {str(e)}")
                    else:
                        # Mode Stand-alone / Simulasi fallback: Login administratif
                        st.session_state["logged_in"] = True
                        st.session_state["username"] = username.strip()
                        st.session_state["full_name"] = f"Admin {username.strip().capitalize()}"
                        st.session_state["last_activity"] = time.time()
                        st.session_state["login_time"] = time.strftime("%Y-%m-%d %H:%M:%S")
                        st.session_state["is_demo"] = True
                        st.session_state["session_expired"] = False
                        st.success("🎉 Memasuki sistem inventaris...")
                        time.sleep(0.8)
                        st.rerun()

        st.markdown("""
        <div class="login-footer-text">
            Sate Taichan Kalcer © 2026 • Management & Inventory System
        </div>
        """, unsafe_allow_html=True)

# Panggil fungsi render jika dijalankan secara langsung oleh Streamlit
if __name__ == "__main__":
    render_login_page()
