import streamlit as st
import time
import datetime
from utils.auth_guard import require_login
from components.header import render_header
from components.sidebar import render_sidebar
from components.form import render_form_container
from components.ui import inject_custom_css
from services.product_service import get_products_list
from services.stock_service import add_stock

def render_add_stock_page():
    require_login()
    inject_custom_css()
    render_sidebar()
    
    render_header("Tambah Bahan", "Pencatatan Penambahan Stok (Inbound)")
    
    try:
        products = get_products_list()
    except Exception as e:
        st.error(f"⚠️ Gagal memuat daftar produk: {str(e)}")
        return
        
    if not products:
        st.warning("Belum ada produk yang terdaftar di sistem. Harap tambahkan produk terlebih dahulu di halaman Kelola Produk.")
        return
        
    products_sorted = sorted(products, key=lambda x: x["product_name"])
    product_names = [p["product_name"] for p in products_sorted]
    
    col1, col2 = st.columns([2, 1])
    
    with col1:
        # Reusable form container header
        render_form_container("📥 Form Penambahan Stok", accent_color="#2E7D32")
        
        with st.form("form_tambah_stok", clear_on_submit=True):
            selected_prod_name = st.selectbox("Pilih Produk / Bahan Baku *", product_names)
            prod_selected = next(p for p in products if p["product_name"] == selected_prod_name)
            
            form_col1, form_col2 = st.columns([3, 1])
            with form_col1:
                quantity = st.number_input(
                    "Jumlah Tambah Stok *", 
                    min_value=0.0, 
                    value=1.0, 
                    step=1.0, 
                    format="%.2f",
                    help="Masukkan angka penambahan stok."
                )
            with form_col2:
                st.text_input("Satuan", value=prod_selected["unit"], disabled=True)
                
            note = st.text_input(
                "Catatan Tambahan", 
                placeholder="Misal: Nomor invoice supplier, kualitas barang, dll.",
                help="Beri keterangan sumber pengadaan jika diperlukan."
            )
            
            transaction_date = st.date_input("Tanggal Transaksi *", value=datetime.date.today())
            
            submit_btn = st.form_submit_button("Simpan Transaksi Masuk", use_container_width=True)
            
            if submit_btn:
                # Validasi Input
                if quantity <= 0:
                    st.error("⚠️ Jumlah penambahan stok harus lebih besar dari 0.")
                else:
                    now_time = datetime.datetime.now().time()
                    created_at_str = datetime.datetime.combine(transaction_date, now_time).strftime("%Y-%m-%d %H:%M:%S")
                    
                    user_id = st.session_state.get("user_id")
                    
                    try:
                        new_stock = add_stock(
                            product_id=prod_selected["id"],
                            quantity=quantity,
                            note=note,
                            user_id=user_id,
                            date_str=created_at_str
                        )
                        st.success(f"🎉 Sukses menambahkan **{quantity} {prod_selected['unit']}** ke produk **{prod_selected['product_name']}** pada tanggal **{transaction_date}**! (Stok baru: {new_stock} {prod_selected['unit']})")
                        time.sleep(1.0)
                        st.rerun()
                    except ValueError as ve:
                        st.error(f"⚠️ {str(ve)}")
                    except Exception as e:
                        st.error(f"⚠️ Terjadi kesalahan database: {str(e)}")

    with col2:
        prod_selected = next(p for p in products if p["product_name"] == selected_prod_name)
        with st.container(border=True):
            st.subheader("📊 Info Stok Saat Ini")
            st.caption(prod_selected['category'].upper())
            st.markdown(f"### {prod_selected['product_name']}")
            st.metric(label="Stok Saat Ini", value=f"{prod_selected['stock']} {prod_selected['unit']}")
            st.divider()
            st.markdown(f"**Batas Minimum:** {prod_selected['minimum_stock']} {prod_selected['unit']}")
            status_str = "⚠️ Hampir Habis" if prod_selected['stock'] <= prod_selected['minimum_stock'] else "🟢 Aman"
            st.markdown(f"**Status Keamanan:** {status_str}")

if __name__ == "__main__":
    render_add_stock_page()
