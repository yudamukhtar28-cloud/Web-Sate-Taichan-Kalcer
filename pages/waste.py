import streamlit as st
import time
import datetime
import pandas as pd
from utils.auth_guard import require_login
from components.header import render_header
from components.sidebar import render_sidebar
from components.table import render_table
from components.form import render_form_container
from components.ui import inject_custom_css
from services.product_service import get_products_list
from services.stock_service import record_waste
from services.db_service import fetch_waste_logs

def render_waste_page():
    require_login()
    inject_custom_css()
    render_sidebar()
    
    render_header("Waste Tracker", "Pencatatan & Pemantauan Bahan Baku Rusak / Terbuang")
    
    try:
        products = get_products_list()
    except Exception as e:
        st.error(f"⚠️ Gagal memuat daftar produk: {str(e)}")
        return
        
    is_demo = st.session_state.get("is_demo", True)
    if is_demo:
        waste_logs = st.session_state.get("waste", [])
    else:
        try:
            waste_logs = fetch_waste_logs()
        except Exception:
            waste_logs = []
    
    if not products:
        st.warning("Belum ada produk yang terdaftar di sistem. Harap tambahkan produk terlebih dahulu di halaman Kelola Produk.")
        return
        
    products_sorted = sorted(products, key=lambda x: x["product_name"])
    product_names = [p["product_name"] for p in products_sorted]
    
    col_form, col_info = st.columns([1.8, 1.2])
    
    with col_form:
        render_form_container("🗑️ Form Pencatatan Bahan Terbuang (Waste)", accent_color="#FBC02D")
        
        with st.form("form_waste_log", clear_on_submit=True):
            selected_prod_name = st.selectbox("Pilih Produk / Bahan *", product_names)
            prod_selected = next(p for p in products if p["product_name"] == selected_prod_name)
            
            form_col1, form_col2 = st.columns([3, 1])
            with form_col1:
                quantity = st.number_input(
                    "Jumlah Terbuang *", 
                    min_value=0.0, 
                    value=0.5, 
                    step=0.5, 
                    format="%.2f",
                    help="Berapa banyak bahan baku yang terbuang/rusak?"
                )
            with form_col2:
                st.text_input("Satuan", value=prod_selected["unit"], disabled=True)
                
            reason = st.text_input(
                "Alasan Rusak / Terbuang *", 
                placeholder="Misal: Daging bau menyengat, lontong berlendir, cabai busuk, dll."
            )
            
            incident_date = st.date_input("Tanggal Terjadi", value=datetime.date.today())
            
            submit_btn = st.form_submit_button("Simpan Data Waste", use_container_width=True)
            
            if submit_btn:
                if not reason.strip():
                    st.error("⚠️ Alasan bahan baku rusak / terbuang wajib diisi.")
                elif quantity <= 0:
                    st.error("⚠️ Kuantitas waste harus lebih besar dari 0.")
                elif quantity > prod_selected["stock"]:
                    st.error(f"⚠️ Kuantitas waste melebihi stok! Stok saat ini adalah **{prod_selected['stock']} {prod_selected['unit']}**.")
                else:
                    now_time = datetime.datetime.now().time()
                    created_at_str = datetime.datetime.combine(incident_date, now_time).strftime("%Y-%m-%d %H:%M:%S")
                    user_id = st.session_state.get("user_id")
                    
                    try:
                        new_stock = record_waste(
                            product_id=prod_selected["id"],
                            quantity=quantity,
                            reason=reason,
                            user_id=user_id,
                            date_str=created_at_str
                        )
                        st.success(f"🗑️ Data waste berhasil disimpan! Stok **{prod_selected['product_name']}** dikurangi sebanyak **{quantity} {prod_selected['unit']}** (Sisa stok: {new_stock} {prod_selected['unit']}).")
                        time.sleep(1.0)
                        st.rerun()
                    except ValueError as ve:
                        st.error(f"⚠️ {str(ve)}")
                    except Exception as e:
                        st.error(f"⚠️ Terjadi kesalahan database: {str(e)}")

    with col_info:
        with st.container(border=True):
            st.subheader("📌 Pentingnya Waste Tracking")
            st.write("Pencatatan waste (bahan terbuang) membantu mendeteksi inefisiensi operasional, menjaga akurasi stok gudang, dan mengontrol HPP (Harga Pokok Penjualan) secara akurat.")
            st.markdown("##### Kategori Waste Umum:")
            st.markdown("""
            - **Expired**: Bahan kedaluwarsa atau busuk (misal: sayur, cabai).
            - **Damage**: Kemasan rusak, tumpah, atau cacat saat pengiriman.
            - **Quality Control**: Bahan tidak sesuai spesifikasi kelayakan saji.
            - **Overproduction**: Sisa makanan yang tidak terjual di akhir shift.
            """)

    # 2. Tabel Riwayat Waste
    st.subheader("📋 Riwayat Bahan Baku Rusak / Terbuang")
    
    if waste_logs:
        df_waste = pd.DataFrame(waste_logs)
        df_waste = df_waste.sort_values(by="created_at", ascending=False)
        
        df_disp = df_waste[['created_at', 'product_name', 'quantity', 'reason', 'admin']].copy()
        df_disp.columns = ['Tanggal', 'Produk', 'Jumlah', 'Alasan', 'Admin']
        
        render_table(
            df_disp,
            column_config={
                "Tanggal": st.column_config.TextColumn("Tanggal", width="medium"),
                "Produk": st.column_config.TextColumn("Produk", width="medium"),
                "Jumlah": st.column_config.NumberColumn("Jumlah", format="%.2f"),
                "Alasan": st.column_config.TextColumn("Alasan", width="large"),
                "Admin": st.column_config.TextColumn("Admin")
            }
        )
    else:
        st.info("Belum ada riwayat bahan terbuang yang dicatat.")

if __name__ == "__main__":
    render_waste_page()
