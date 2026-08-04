import streamlit as st

def inject_custom_css():
    """
    Menyuntikkan Design System & CSS kustom yang bersih dan spesifik.
    Menggunakan Google Font Outfit dan selector spesifik tanpa merusak layout native Streamlit.
    """
    st.markdown("""
        <style>
        @import url('https://fonts.googleapis.com/css2?family=Outfit:wght@300;400;500;600;700;800&display=swap');
        
        /* 1. SCOPED CONTAINER & TYPOGRAPHY SYSTEM */
        .stAppViewContainer > .main {
            max-width: 1200px !important;
            margin: 0 auto !important;
            padding: 1.5rem 1rem !important;
        }

        .stApp {
            font-family: 'Outfit', sans-serif !important;
            background-color: #F8FAF8 !important;
        }

        /* 2. BUTTON STYLING (SPECIFIC SELECTORS) */
        div.stButton > button {
            font-family: 'Outfit', sans-serif !important;
            border-radius: 8px !important;
            font-weight: 600 !important;
            font-size: 0.95rem !important;
            padding: 0.5rem 1.2rem !important;
            border: 1px solid #CBD5E1 !important;
            background-color: #2E7D32 !important;
            color: #FFFFFF !important;
        }

        div.stButton > button:hover {
            background-color: #1B5E20 !important;
            color: #FFFFFF !important;
            border-color: #1B5E20 !important;
        }

        /* Secondary Button Specific Selector */
        div.stButton > button[kind="secondary"] {
            background-color: #FFFFFF !important;
            color: #1E293B !important;
            border: 1px solid #CBD5E1 !important;
        }

        div.stButton > button[kind="secondary"]:hover {
            border-color: #2E7D32 !important;
            color: #2E7D32 !important;
            background-color: #F8FAF8 !important;
        }

        /* 3. SIDEBAR STYLING */
        section[data-testid="stSidebar"] {
            background-color: #FFFFFF !important;
            border-right: 1px solid #E2E8F0 !important;
        }

        /* 4. CLEANUP HEADER & FOOTER */
        footer {visibility: hidden;}
        #MainMenu {visibility: hidden;}
        header[data-testid="stHeader"] {
            background: transparent !important;
        }
        </style>
    """, unsafe_allow_html=True)

def header(title: str, subtitle: str = ""):
    """
    Header premium menggunakan komponen Streamlit native.
    """
    inject_custom_css()
    
    st.title("🍢 Sate Taichan Kalcer")
    if subtitle:
        st.subheader(f"{title} — {subtitle}")
    else:
        st.subheader(title)
        
    if st.session_state.get("logged_in", False):
        full_name = st.session_state.get("full_name", "Admin")
        st.caption(f"👤 Login sebagai: **{full_name}**")
        
    st.divider()

def metric_card(label: str, value: str, icon: str, delta: str = None, delta_type: str = "normal"):
    """
    Metric Card kustom menggunakan komponen st.metric native Streamlit.
    Menjamin tinggi sama, lebar sama, tidak overflow, dan tanpa HTML di dalam card.
    """
    full_label = f"{icon} {label}" if icon else label
    st.metric(
        label=full_label,
        value=value,
        delta=delta,
        delta_color="normal" if delta_type == "normal" else ("inverse" if delta_type == "danger" else "off")
    )

def status_badge(text: str, badge_type: str = "success") -> str:
    """
    Mengembalikan string badge teks sederhana tanpa HTML yang merusak layout.
    """
    badges = {
        "success": f"🟢 {text}",
        "warning": f"⚠️ {text}",
        "danger": f"🔴 {text}",
        "info": f"ℹ️ {text}"
    }
    return badges.get(badge_type, f"● {text}")

def render_dialog_header(title: str, subtitle: str = ""):
    """
    Helper header visual untuk modal dialog menggunakan Streamlit native.
    """
    st.subheader(title)
    if subtitle:
        st.caption(subtitle)
    st.divider()
