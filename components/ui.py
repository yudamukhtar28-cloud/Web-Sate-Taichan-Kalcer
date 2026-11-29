import streamlit as st

def inject_custom_css():
    """
    Menyuntikkan Design System & CSS kustom: Premium Modern Kitchen Inventory SaaS.
    Palet Warna:
      - Forest Green: #234735 (Primary / Sidebar / Brand)
      - Deep Olive:   #344E41 (Secondary Dark / Focus / Borders)
      - Sage Green:   #A3B89C (Accents / Subtle Badges)
      - Warm Cream:   #F7F5EF (Canvas Background)
      - Pure White:   #FFFFFF (Card & Content Surface)
      - Muted Orange: #E8A05A (Warning / Menipis)
      - Soft Red:     #D96C63 (Danger / Defisit / Waste)
      - Charcoal:     #27332C (Primary Text Typography)
    """
    st.markdown("""
        <style>
        @import url('https://fonts.googleapis.com/css2?family=Plus+Jakarta+Sans:wght@300;400;500;600;700;800&family=Inter:wght@400;500;600;700&display=swap');
        
        /* ── 1. GLOBAL RESET & BASE THEME ───────────────────────── */
        :root {
            --forest-green: #234735;
            --deep-olive: #344E41;
            --sage-green: #A3B89C;
            --warm-cream: #F7F5EF;
            --pure-white: #FFFFFF;
            --muted-orange: #E8A05A;
            --soft-red: #D96C63;
            --charcoal: #27332C;
            --muted-subtext: #5A6B60;
            --border-soft: #E2E7DF;
            --shadow-subtle: 0 4px 20px -2px rgba(35, 71, 53, 0.05), 0 2px 6px -1px rgba(35, 71, 53, 0.02);
            --shadow-card-hover: 0 10px 25px -3px rgba(35, 71, 53, 0.08), 0 4px 10px -2px rgba(35, 71, 53, 0.04);
            --radius-card: 14px;
            --radius-btn: 10px;
            --radius-input: 10px;
        }

        html, body, [class*="css"] {
            font-family: 'Plus Jakarta Sans', 'Inter', -apple-system, BlinkMacSystemFont, sans-serif !important;
        }

        .stApp {
            background-color: #F7F5EF !important;
            color: #27332C !important;
            font-family: 'Plus Jakarta Sans', 'Inter', sans-serif !important;
        }

        .stAppViewContainer {
            background-color: #F7F5EF !important;
        }

        .stAppViewContainer > .main {
            max-width: 1260px !important;
            margin: 0 auto !important;
            padding: 1.5rem 1.25rem 3.5rem 1.25rem !important;
        }

        .stMainBlockContainer {
            padding-top: 1.25rem !important;
            padding-bottom: 3rem !important;
        }

        /* ── 2. SIDEBAR NAVIGATION STYLING ──────────────────────── */
        section[data-testid="stSidebar"] {
            background-color: #234735 !important;
            border-right: 1px solid rgba(255, 255, 255, 0.08) !important;
            box-shadow: 4px 0 24px rgba(35, 71, 53, 0.12) !important;
        }

        section[data-testid="stSidebar"] * {
            color: #F7F5EF;
        }

        section[data-testid="stSidebar"] hr {
            border-color: rgba(255, 255, 255, 0.12) !important;
            margin: 1rem 0 !important;
        }

        /* Navigation items in Streamlit 1.31+ */
        section[data-testid="stSidebar"] [data-testid="stSidebarNavLink"] {
            border-radius: 10px !important;
            padding: 0.65rem 0.95rem !important;
            margin: 0.25rem 0 !important;
            color: #D6E0D4 !important;
            font-weight: 500 !important;
            font-size: 0.92rem !important;
            transition: all 0.2s cubic-bezier(0.4, 0, 0.2, 1) !important;
        }

        section[data-testid="stSidebar"] [data-testid="stSidebarNavLink"]:hover {
            background-color: rgba(255, 255, 255, 0.09) !important;
            color: #FFFFFF !important;
            transform: translateX(3px) !important;
        }

        section[data-testid="stSidebar"] [data-testid="stSidebarNavLink"][aria-current="page"] {
            background: linear-gradient(135deg, rgba(163, 184, 156, 0.25) 0%, rgba(52, 78, 65, 0.7) 100%) !important;
            color: #FFFFFF !important;
            font-weight: 700 !important;
            border-left: 3.5px solid #A3B89C !important;
            box-shadow: 0 4px 14px rgba(0, 0, 0, 0.18) !important;
        }

        section[data-testid="stSidebar"] [data-testid="stSidebarNavLink"][aria-current="page"] span {
            color: #FFFFFF !important;
        }

        /* ── 3. CARDS & CONTAINERS ───────────────────────────────── */
        div[data-testid="stVerticalBlockBorderWrapper"] {
            background-color: #FFFFFF !important;
            border: 1px solid #E2E7DF !important;
            border-radius: 14px !important;
            box-shadow: 0 4px 20px -2px rgba(35, 71, 53, 0.05), 0 2px 6px -1px rgba(35, 71, 53, 0.02) !important;
            padding: 1.25rem !important;
            transition: all 0.2s ease !important;
        }

        div[data-testid="stVerticalBlockBorderWrapper"]:hover {
            border-color: #D0DBD8 !important;
        }

        /* Nested cards inside containers */
        div[data-testid="stVerticalBlockBorderWrapper"] div[data-testid="stVerticalBlockBorderWrapper"] {
            background-color: #FAFBF9 !important;
            border: 1px solid #E2E7DF !important;
            border-radius: 10px !important;
            box-shadow: none !important;
            padding: 0.85rem 1rem !important;
            margin-bottom: 0.35rem !important;
        }

        div[data-testid="stVerticalBlockBorderWrapper"] div[data-testid="stVerticalBlockBorderWrapper"]:hover {
            background-color: #F4F7F4 !important;
            border-color: #A3B89C !important;
        }

        /* ── 4. METRIC CARDS ─────────────────────────────────────── */
        div[data-testid="stMetric"] {
            background-color: #FFFFFF !important;
            border: 1px solid #E2E7DF !important;
            border-radius: 14px !important;
            padding: 1.15rem 1.25rem !important;
            box-shadow: 0 4px 16px -2px rgba(35, 71, 53, 0.04) !important;
            transition: transform 0.2s ease, box-shadow 0.2s ease, border-color 0.2s ease !important;
        }

        div[data-testid="stMetric"]:hover {
            transform: translateY(-2px) !important;
            box-shadow: 0 8px 24px -4px rgba(35, 71, 53, 0.08) !important;
            border-color: #A3B89C !important;
        }

        div[data-testid="stMetricLabel"] {
            font-size: 0.8rem !important;
            font-weight: 700 !important;
            color: #5A6B60 !important;
            text-transform: uppercase !important;
            letter-spacing: 0.04em !important;
            margin-bottom: 0.35rem !important;
        }

        div[data-testid="stMetricValue"] {
            font-size: 1.85rem !important;
            font-weight: 800 !important;
            color: #234735 !important;
            letter-spacing: -0.02em !important;
            line-height: 1.2 !important;
        }

        div[data-testid="stMetricDelta"] {
            font-size: 0.82rem !important;
            font-weight: 600 !important;
        }

        /* ── 5. BUTTONS (PRIMARY & SECONDARY) ────────────────────── */
        div.stButton > button {
            font-family: 'Plus Jakarta Sans', sans-serif !important;
            border-radius: 10px !important;
            font-weight: 600 !important;
            font-size: 0.92rem !important;
            padding: 0.55rem 1.25rem !important;
            letter-spacing: 0.01em !important;
            transition: all 0.2s cubic-bezier(0.4, 0, 0.2, 1) !important;
            cursor: pointer !important;
        }

        /* Primary Button */
        div.stButton > button,
        div.stButton > button[kind="primary"] {
            background-color: #234735 !important;
            color: #FFFFFF !important;
            border: 1px solid #234735 !important;
            box-shadow: 0 2px 8px rgba(35, 71, 53, 0.18) !important;
        }

        div.stButton > button:hover,
        div.stButton > button[kind="primary"]:hover {
            background-color: #173324 !important;
            border-color: #173324 !important;
            color: #FFFFFF !important;
            box-shadow: 0 4px 14px rgba(35, 71, 53, 0.28) !important;
            transform: translateY(-1px) !important;
        }

        div.stButton > button:active,
        div.stButton > button[kind="primary"]:active {
            transform: translateY(0) !important;
        }

        /* Secondary Button */
        div.stButton > button[kind="secondary"] {
            background-color: #FFFFFF !important;
            color: #27332C !important;
            border: 1px solid #D2DBCF !important;
            box-shadow: 0 1px 4px rgba(0, 0, 0, 0.04) !important;
        }

        div.stButton > button[kind="secondary"]:hover {
            background-color: #F7F5EF !important;
            border-color: #A3B89C !important;
            color: #234735 !important;
            transform: translateY(-1px) !important;
        }

        /* Disabled Button */
        div.stButton > button:disabled {
            background-color: #E2E7DF !important;
            border-color: #E2E7DF !important;
            color: #8D9D92 !important;
            cursor: not-allowed !important;
            box-shadow: none !important;
            transform: none !important;
        }

        /* ── 6. FORM INPUTS & SELECTS ────────────────────────────── */
        div[data-testid="stTextInput"] input,
        div[data-testid="stNumberInput"] input,
        div[data-testid="stDateInput"] input,
        div[data-baseweb="input"] input,
        div[data-baseweb="textarea"] textarea {
            border-radius: 10px !important;
            border: 1px solid #D2DBCF !important;
            background-color: #FFFFFF !important;
            color: #27332C !important;
            font-family: 'Plus Jakarta Sans', sans-serif !important;
            font-size: 0.94rem !important;
            padding: 0.55rem 0.85rem !important;
            transition: border-color 0.2s ease, box-shadow 0.2s ease !important;
        }

        div[data-testid="stTextInput"] input:focus,
        div[data-testid="stNumberInput"] input:focus,
        div[data-testid="stDateInput"] input:focus,
        div[data-baseweb="input"]:focus-within {
            border-color: #234735 !important;
            box-shadow: 0 0 0 3px rgba(35, 71, 53, 0.14) !important;
        }

        div[data-baseweb="select"] > div {
            border-radius: 10px !important;
            border: 1px solid #D2DBCF !important;
            background-color: #FFFFFF !important;
            font-family: 'Plus Jakarta Sans', sans-serif !important;
            transition: border-color 0.2s ease, box-shadow 0.2s ease !important;
        }

        div[data-baseweb="select"]:focus-within > div {
            border-color: #234735 !important;
            box-shadow: 0 0 0 3px rgba(35, 71, 53, 0.14) !important;
        }

        label[data-testid="stWidgetLabel"] p {
            font-size: 0.88rem !important;
            font-weight: 600 !important;
            color: #27332C !important;
            margin-bottom: 0.25rem !important;
        }

        /* ── 7. DATAFRAMES & TABLES ──────────────────────────────── */
        div[data-testid="stDataFrame"] {
            border: 1px solid #E2E7DF !important;
            border-radius: 12px !important;
            background-color: #FFFFFF !important;
            box-shadow: 0 2px 10px rgba(35, 71, 53, 0.03) !important;
            overflow: hidden !important;
        }

        /* ── 8. CALLOUTS & ALERTS ────────────────────────────────── */
        div[data-testid="stAlert"] {
            border-radius: 12px !important;
            font-family: 'Plus Jakarta Sans', sans-serif !important;
            padding: 0.85rem 1.15rem !important;
            border-width: 1px 1px 1px 4px !important;
            border-style: solid !important;
            box-shadow: 0 2px 8px rgba(0, 0, 0, 0.03) !important;
        }

        /* Success Alert */
        div[data-testid="stAlert"]:has([data-testid="stNotificationContentSuccess"]) {
            background-color: #F0F6F2 !important;
            border-color: #234735 !important;
            color: #234735 !important;
        }

        /* Warning Alert */
        div[data-testid="stAlert"]:has([data-testid="stNotificationContentWarning"]) {
            background-color: #FEF8F0 !important;
            border-color: #E8A05A !important;
            color: #8C4E0B !important;
        }

        /* Error Alert */
        div[data-testid="stAlert"]:has([data-testid="stNotificationContentError"]) {
            background-color: #FDF3F2 !important;
            border-color: #D96C63 !important;
            color: #8B2C24 !important;
        }

        /* Info Alert */
        div[data-testid="stAlert"]:has([data-testid="stNotificationContentInfo"]) {
            background-color: #F4F7F4 !important;
            border-color: #344E41 !important;
            color: #27332C !important;
        }

        /* ── 9. TABS ─────────────────────────────────────────────── */
        div[data-testid="stTabs"] button[data-baseweb="tab"] {
            font-family: 'Plus Jakarta Sans', sans-serif !important;
            font-weight: 600 !important;
            color: #5A6B60 !important;
            padding: 0.65rem 1.25rem !important;
            border-radius: 8px 8px 0 0 !important;
            transition: all 0.2s ease !important;
        }

        div[data-testid="stTabs"] button[data-baseweb="tab"][aria-selected="true"] {
            color: #234735 !important;
            border-bottom: 2.5px solid #234735 !important;
        }

        div[data-testid="stTabs"] button[data-baseweb="tab"]:hover {
            color: #234735 !important;
        }

        /* ── 10. DIALOGS / MODALS ────────────────────────────────── */
        div[role="dialog"] {
            border-radius: 16px !important;
            border: 1px solid #E2E7DF !important;
            box-shadow: 0 24px 48px -12px rgba(35, 71, 53, 0.2) !important;
            background-color: #FFFFFF !important;
        }

        /* ── 11. HEADINGS & TYPOGRAPHY HIERARCHY ─────────────────── */
        h1, h2, h3, h4, h5, h6 {
            font-family: 'Plus Jakarta Sans', sans-serif !important;
            color: #234735 !important;
            font-weight: 700 !important;
            letter-spacing: -0.015em !important;
        }

        hr {
            border-color: #E2E7DF !important;
            margin: 1.5rem 0 !important;
        }

        /* ── 12. CLEANUP HEADER & FOOTER ─────────────────────────── */
        footer { visibility: hidden !important; height: 0 !important; }
        #MainMenu { visibility: hidden !important; }
        header[data-testid="stHeader"] { background: transparent !important; }

        /* ── 13. BESPOKE HEADER COMPONENT STYLING ────────────────── */
        .header-container {
            margin-bottom: 0.25rem;
        }

        .header-badge {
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
            margin-bottom: 8px;
            border: 1px solid rgba(163, 184, 156, 0.4);
        }

        .header-main-title {
            font-size: 1.85rem !important;
            font-weight: 800 !important;
            color: #234735 !important;
            margin: 0 0 4px 0 !important;
            letter-spacing: -0.02em !important;
            line-height: 1.2 !important;
        }

        .header-sub-title {
            font-size: 0.95rem !important;
            color: #5A6B60 !important;
            margin: 0 !important;
            line-height: 1.4 !important;
        }

        .header-admin-pill {
            display: flex;
            align-items: center;
            gap: 10px;
            background-color: #FFFFFF;
            border: 1px solid #E2E7DF;
            border-radius: 12px;
            padding: 8px 14px;
            box-shadow: 0 2px 8px rgba(35, 71, 53, 0.04);
            margin-top: 8px;
        }

        .header-admin-avatar {
            width: 32px;
            height: 32px;
            border-radius: 50%;
            background-color: #EAEFE8;
            color: #234735;
            display: flex;
            align-items: center;
            justify-content: center;
            font-size: 14px;
            border: 1px solid #A3B89C;
        }

        .header-admin-info {
            display: flex;
            flex-direction: column;
            line-height: 1.2;
        }

        .header-admin-label {
            font-size: 0.7rem;
            color: #5A6B60;
            text-transform: uppercase;
            letter-spacing: 0.04em;
            font-weight: 600;
        }

        .header-admin-name {
            font-size: 0.88rem;
            color: #234735;
            font-weight: 700;
        }

        .header-separator {
            height: 1px;
            background: linear-gradient(90deg, #E2E7DF 0%, rgba(226, 231, 223, 0.2) 100%);
            margin: 1.25rem 0 1.5rem 0;
        }

        /* ── 14. SECTION HEADERS & EMPTY STATES ──────────────────── */
        .section-header-container {
            display: flex;
            align-items: center;
            justify-content: space-between;
            margin: 1.6rem 0 0.85rem 0;
            flex-wrap: wrap;
            gap: 8px;
        }

        .section-header-left {
            display: flex;
            flex-direction: column;
            gap: 2px;
        }

        .section-header-title {
            margin: 0 !important;
            font-size: 1.25rem !important;
            font-weight: 800 !important;
            color: #234735 !important;
            letter-spacing: -0.015em !important;
        }

        .section-header-sub {
            margin: 0 !important;
            font-size: 0.84rem !important;
            color: #5A6B60 !important;
            line-height: 1.3 !important;
        }

        .section-header-badge {
            font-size: 0.74rem;
            color: #234735;
            background-color: #EAEFE8;
            padding: 4px 12px;
            border-radius: 20px;
            border: 1px solid rgba(163, 184, 156, 0.4);
            font-weight: 700;
            letter-spacing: 0.02em;
        }

        .empty-state-box {
            background-color: #FFFFFF;
            border: 1.5px dashed #D2DBCF;
            border-radius: 14px;
            padding: 2.75rem 1.75rem;
            text-align: center;
            margin: 1rem 0;
            box-shadow: 0 2px 10px rgba(35, 71, 53, 0.02);
        }

        .empty-state-icon {
            font-size: 2.75rem;
            margin-bottom: 0.65rem;
            line-height: 1;
        }

        .empty-state-title {
            font-size: 1.1rem;
            font-weight: 800;
            color: #234735;
            margin-bottom: 0.35rem;
        }

        .empty-state-desc {
            font-size: 0.88rem;
            color: #5A6B60;
            max-width: 500px;
            margin: 0 auto;
            line-height: 1.5;
        }

        /* Quick Stat Pill Card */
        .quick-stat-bar {
            display: flex;
            gap: 12px;
            flex-wrap: wrap;
            margin-bottom: 1.25rem;
        }

        .quick-stat-pill {
            background: #FFFFFF;
            border: 1px solid #E2E7DF;
            border-radius: 12px;
            padding: 8px 16px;
            display: inline-flex;
            align-items: center;
            gap: 10px;
            box-shadow: 0 2px 8px rgba(35, 71, 53, 0.03);
            transition: all 0.2s ease;
        }

        .quick-stat-pill:hover {
            border-color: #A3B89C;
            transform: translateY(-1px);
        }

        .quick-stat-icon {
            font-size: 1.2rem;
            line-height: 1;
        }

        .quick-stat-lbl {
            font-size: 0.72rem;
            color: #5A6B60;
            text-transform: uppercase;
            letter-spacing: 0.04em;
            font-weight: 600;
        }

        .quick-stat-val {
            font-size: 1rem;
            font-weight: 800;
            color: #234735;
            line-height: 1;
        }
        </style>
    """, unsafe_allow_html=True)

def header(title: str, subtitle: str = ""):
    """
    Header premium modern kitchen inventory SaaS.
    """
    inject_custom_css()
    
    col_left, col_right = st.columns([3, 1.2])
    with col_left:
        st.markdown(f"""
        <div class="header-container">
            <div class="header-badge">🌿 SATE TAICHAN KALCER • INVENTARIS</div>
            <h1 class="header-main-title">{title}</h1>
            {f'<p class="header-sub-title">{subtitle}</p>' if subtitle else ''}
        </div>
        """, unsafe_allow_html=True)
        
    with col_right:
        if st.session_state.get("logged_in", False):
            full_name = st.session_state.get("full_name", "Admin")
            st.markdown(f"""
            <div class="header-admin-pill">
                <div class="header-admin-avatar">👤</div>
                <div class="header-admin-info">
                    <span class="header-admin-label">Administrator</span>
                    <strong class="header-admin-name">{full_name}</strong>
                </div>
            </div>
            """, unsafe_allow_html=True)
            
    st.markdown('<div class="header-separator"></div>', unsafe_allow_html=True)

def render_section_header(title: str, subtitle: str = "", badge: str = ""):
    """
    Header seksi halaman untuk pemisahan visual yang elegan.
    """
    badge_html = f'<span class="section-header-badge">{badge}</span>' if badge else ""
    sub_html = f'<p class="section-header-sub">{subtitle}</p>' if subtitle else ""
    st.markdown(f"""
    <div class="section-header-container">
        <div class="section-header-left">
            <h3 class="section-header-title">{title}</h3>
            {sub_html}
        </div>
        {badge_html}
    </div>
    """, unsafe_allow_html=True)

def render_empty_state(icon: str, title: str, description: str):
    """
    Komponen empty state elegan untuk tampilan data kosong atau filter nihil.
    """
    st.markdown(f"""
    <div class="empty-state-box">
        <div class="empty-state-icon">{icon}</div>
        <div class="empty-state-title">{title}</div>
        <div class="empty-state-desc">{description}</div>
    </div>
    """, unsafe_allow_html=True)

def metric_card(label: str, value: str, icon: str, delta: str = None, delta_type: str = "normal"):
    """
    Metric Card kustom menggunakan komponen st.metric native Streamlit.
    Menjamin konsistensi ukuran dan visual mewah.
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
    Mengembalikan string badge teks konsisten.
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
    Helper header visual untuk modal dialog.
    """
    st.subheader(title)
    if subtitle:
        st.caption(subtitle)
    st.divider()
