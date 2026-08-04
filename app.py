import streamlit as st
from config.settings import init_session_state
from services.auth_service import check_session

# 1. Konfigurasi Awal Halaman Streamlit (Wajib dipanggil pertama kali)
st.set_page_config(
    page_title="Sate Taichan Kalcer - Inventaris",
    page_icon="🍢",
    layout="wide",
    initial_sidebar_state="expanded"
)

# 2. Inisialisasi Dummy Data / Session State
init_session_state()

# 3. Validasi Keaktifan Sesi (Idle Timeout Guard)
# Jika user sudah login tapi idle melebihi batas waktu, otomatis dilogout
check_session()

# 4. Ambil Status Login Terkini
is_logged_in = st.session_state.get("logged_in", False)

# 5. Konfigurasi Navigasi Dinamis (Streamlit v1.31+)
# Sidebar hanya menampilkan halaman Login jika belum masuk.
# Jika sudah masuk, tampilkan menu Dashboard dan seluruh fitur operasional.
if not is_logged_in:
    login_page = st.Page("pages/login.py", title="Masuk Admin", icon=":material/lock:")
    pg = st.navigation([login_page])
else:
    dashboard_page = st.Page("pages/dashboard.py", title="Dashboard", icon=":material/dashboard:", default=True)
    products_page = st.Page("pages/products.py", title="Kelola Produk", icon=":material/inventory_2:")
    add_stock_page = st.Page("pages/add_stock.py", title="Tambah Bahan", icon=":material/add_circle:")
    reduce_stock_page = st.Page("pages/reduce_stock.py", title="Potong Stok", icon=":material/remove_circle:")
    stock_log_page = st.Page("pages/stock_log.py", title="Stock Log", icon=":material/receipt_long:")
    waste_page = st.Page("pages/waste.py", title="Waste Tracker", icon=":material/delete_outline:")
    production_calculator_page = st.Page("pages/production_calculator.py", title="Kalkulator Produksi", icon=":material/calculate:")
    logout_page = st.Page("pages/logout.py", title="Logout", icon=":material/logout:")
    
    pg = st.navigation([
        dashboard_page,
        products_page,
        add_stock_page,
        reduce_stock_page,
        stock_log_page,
        waste_page,
        production_calculator_page,
        logout_page
    ])

# 6. Render Halaman Terpilih
pg.run()
