import streamlit as st
import pandas as pd
import datetime
from utils.auth_guard import require_login
from components.header import render_header
from components.sidebar import render_sidebar
from components.table import render_table
from components.ui import inject_custom_css
from services.product_service import get_products_list
from services.stock_service import get_stock_logs

def render_stock_log_page():
    require_login()
    inject_custom_css()
    render_sidebar()
    
    render_header("Stock Log", "Riwayat Aktivitas & Audit Trail Stok")
    
    try:
        stock_logs = get_stock_logs()
        products = get_products_list()
    except Exception as e:
        st.error(f"⚠️ Gagal memuat data dari database: {str(e)}")
        return
        
    if not stock_logs:
        st.info("Belum ada riwayat aktivitas stok tercatat di sistem.")
        return
        
    st.subheader("🔍 Filter Riwayat Stok")
    
    # Grid Filter
    filter_col1, filter_col2, filter_col3 = st.columns([1.2, 1, 1])
    
    with filter_col1:
        today = datetime.date.today()
        seven_days_ago = today - datetime.timedelta(days=7)
        date_range = st.date_input("Rentang Tanggal", value=(seven_days_ago, today))
        
    with filter_col2:
        activity_options = ["Semua Aktivitas", "INBOUND", "OUTBOUND", "WASTE"]
        selected_activity = st.selectbox("Jenis Aktivitas", activity_options)
        
    with filter_col3:
        product_options = ["Semua Produk"] + sorted(list(set([p["product_name"] for p in products])))
        selected_product = st.selectbox("Pilih Produk", product_options)
        
    # Input Pencarian (Search)
    search_query = st.text_input("🔍 Cari dalam log (Nama Produk, Catatan, Admin)...", placeholder="Ketik kata kunci...")

    # Proses Filtering Data
    filtered_logs = []
    
    start_date, end_date = None, None
    if isinstance(date_range, tuple) and len(date_range) == 2:
        start_date, end_date = date_range
    elif isinstance(date_range, tuple) and len(date_range) == 1:
        start_date = date_range[0]

    for log in stock_logs:
        try:
            log_dt = datetime.datetime.strptime(log["created_at"], "%Y-%m-%d %H:%M:%S").date()
        except ValueError:
            try:
                log_dt = datetime.datetime.fromisoformat(log["created_at"]).date()
            except Exception:
                log_dt = None
        
        # Filter Tanggal
        if log_dt:
            if start_date and log_dt < start_date:
                continue
            if end_date and log_dt > end_date:
                continue
            
        # Filter Aktivitas
        if selected_activity != "Semua Aktivitas" and log["activity"] != selected_activity:
            continue
            
        # Filter Produk
        if selected_product != "Semua Produk" and log["product_name"] != selected_product:
            continue
            
        filtered_logs.append(log)

    if filtered_logs:
        df_logs = pd.DataFrame(filtered_logs)
        df_logs = df_logs.sort_values(by="created_at", ascending=False)
        
        activity_map = {
            "INBOUND": "📥 INBOUND",
            "OUTBOUND": "📤 OUTBOUND",
            "WASTE": "🗑️ WASTE"
        }
        df_logs['Aktivitas'] = df_logs['activity'].map(activity_map)
        
        # Mapping kolom sesuai spesifikasi
        df_display = df_logs[['created_at', 'product_name', 'Aktivitas', 'quantity', 'note', 'admin']].copy()
        df_display.columns = ['Tanggal', 'Nama Produk', 'Jenis Transaksi', 'Jumlah', 'Catatan', 'Admin']
        
        # Filter Pencarian (Search)
        if search_query:
            q = search_query.lower()
            df_display = df_display[
                df_display['Nama Produk'].str.lower().str.contains(q) |
                df_display['Catatan'].str.lower().str.contains(q) |
                df_display['Admin'].str.lower().str.contains(q)
            ]
            
        if not df_display.empty:
            render_table(
                df_display,
                column_config={
                    "Tanggal": st.column_config.TextColumn("Tanggal", width="medium"),
                    "Nama Produk": st.column_config.TextColumn("Nama Produk", width="medium"),
                    "Jenis Transaksi": st.column_config.TextColumn("Jenis Transaksi"),
                    "Jumlah": st.column_config.NumberColumn("Jumlah", format="%.2f"),
                    "Catatan": st.column_config.TextColumn("Catatan", width="large"),
                    "Admin": st.column_config.TextColumn("Admin")
                }
            )
            
            # Fitur Ekspor Data ke CSV
            csv_data = df_display.to_csv(index=False).encode('utf-8')
            
            col_exp1, col_exp2 = st.columns([4, 1.2])
            with col_exp2:
                st.download_button(
                    label="📥 Ekspor Data ke CSV",
                    data=csv_data,
                    file_name=f"stock_log_{datetime.datetime.now().strftime('%Y%m%d_%H%M%S')}.csv",
                    mime="text/csv",
                    use_container_width=True,
                    key="btn_export_csv"
                )
        else:
            st.info("Tidak ada riwayat aktivitas stok yang cocok dengan kata kunci pencarian Anda.")
    else:
        st.info("Tidak ada riwayat aktivitas stok yang cocok dengan kriteria filter Anda.")

if __name__ == "__main__":
    render_stock_log_page()
