import streamlit as st
import pandas as pd
import time
from utils.auth_guard import require_login
from components.header import render_header
from components.sidebar import render_sidebar
from components.table import render_table
from components.ui import inject_custom_css
from config.settings import CATEGORIES
from services.product_service import (
    get_products_list,
    create_product,
    update_product,
    delete_product,
    upload_product_image
)

# Definisi Dialog untuk Tambah Produk
@st.dialog("Tambah Produk Baru")
def add_product_dialog():
    st.caption("Masukkan detail produk baru di bawah ini:")
    
    product_name = st.text_input("Nama Produk *", placeholder="Misal: Daging Ayam Fillet")
    category = st.selectbox("Kategori", CATEGORIES)
    
    col1, col2 = st.columns(2)
    with col1:
        stock = st.number_input("Stok Awal", min_value=0.0, value=0.0, step=0.1)
    with col2:
        unit = st.text_input("Satuan (Unit) *", placeholder="Misal: kg, L, pcs, tusuk")
        
    minimum_stock = st.number_input("Batas Minimum Stok", min_value=0.0, value=5.0, step=1.0)
    
    uploaded_file = st.file_uploader("Upload Foto Produk (Opsional)", type=["png", "jpg", "jpeg", "webp"])
    
    if st.button("Simpan Produk", key="btn_save_new", use_container_width=True):
        # Validasi Form di UI
        if not product_name.strip():
            st.error("⚠️ Nama produk wajib diisi.")
            return
        if not unit.strip():
            st.error("⚠️ Satuan wajib diisi.")
            return
        if stock < 0:
            st.error("⚠️ Stok awal tidak boleh bernilai negatif.")
            return
        if minimum_stock < 0:
            st.error("⚠️ Batas minimum stok tidak boleh bernilai negatif.")
            return
            
        try:
            img_url = upload_product_image(uploaded_file) if uploaded_file else None
            create_product(
                product_name=product_name,
                category=category,
                stock=stock,
                unit=unit,
                minimum_stock=minimum_stock,
                image_url=img_url
            )
            st.success("🎉 Produk berhasil ditambahkan!")
            time.sleep(0.8)
            st.rerun()
        except ValueError as ve:
            st.error(f"⚠️ {str(ve)}")
        except Exception as e:
            st.error(f"⚠️ Terjadi kesalahan: {str(e)}")

# Definisi Dialog untuk Edit Produk
@st.dialog("Edit Produk")
def edit_product_dialog(products):
    if not products:
        st.info("Belum ada produk yang dapat diedit.")
        return
        
    product_names = [p["product_name"] for p in products]
    selected_name = st.selectbox("Pilih Produk yang Ingin Diedit", product_names)
    
    prod = next(p for p in products if p["product_name"] == selected_name)
    
    new_name = st.text_input("Nama Produk", value=prod["product_name"])
    new_category = st.selectbox("Kategori", CATEGORIES, index=CATEGORIES.index(prod["category"]))
    
    col1, col2 = st.columns(2)
    with col1:
        st.text_input("Stok Saat Ini (Hanya Baca)", value=f"{prod['stock']} {prod['unit']}", disabled=True)
    with col2:
        new_unit = st.text_input("Satuan (Unit)", value=prod["unit"])
        
    new_min = st.number_input("Batas Minimum Stok", min_value=0.0, value=float(prod["minimum_stock"]), step=1.0)
    
    if prod.get("image_url"):
        st.image(prod["image_url"], caption="Foto Saat Ini", width=120)
        
    uploaded_file = st.file_uploader("Ganti Foto Produk (Opsional)", type=["png", "jpg", "jpeg", "webp"])
    
    if st.button("Simpan Perubahan", key="btn_save_edit", use_container_width=True):
        if not new_name.strip():
            st.error("⚠️ Nama produk tidak boleh kosong.")
            return
        if not new_unit.strip():
            st.error("⚠️ Satuan tidak boleh kosong.")
            return
        if new_min < 0:
            st.error("⚠️ Batas minimum stok tidak boleh bernilai negatif.")
            return
            
        try:
            img_url = upload_product_image(uploaded_file) if uploaded_file else prod.get("image_url")
            update_product(
                product_id=prod["id"],
                product_name=new_name,
                category=new_category,
                unit=new_unit,
                minimum_stock=new_min,
                image_url=img_url
            )
            st.success("🎉 Produk berhasil diperbarui!")
            time.sleep(0.8)
            st.rerun()
        except ValueError as ve:
            st.error(f"⚠️ {str(ve)}")
        except Exception as e:
            st.error(f"⚠️ Terjadi kesalahan: {str(e)}")

# Definisi Dialog untuk Hapus Produk
@st.dialog("Hapus Produk")
def delete_product_dialog(products):
    if not products:
        st.info("Belum ada produk yang dapat dihapus.")
        return
        
    product_names = [p["product_name"] for p in products]
    selected_name = st.selectbox("Pilih Produk yang Ingin Dihapus", product_names)
    
    prod = next(p for p in products if p["product_name"] == selected_name)
    
    st.warning(f"⚠️ **PERINGATAN: Anda yakin ingin menghapus produk '{selected_name}'?**\n\nTindakan ini bersifat permanen dan akan menghapus seluruh data log & waste terkait di database.")
    
    if st.button("Ya, Hapus Permanen", key="btn_confirm_delete", type="primary", use_container_width=True):
        try:
            delete_product(product_id=prod["id"], product_name=selected_name)
            st.success(f"Produk '{selected_name}' berhasil dihapus.")
            time.sleep(0.8)
            st.rerun()
        except Exception as e:
            st.error(f"⚠️ Gagal menghapus produk: {str(e)}")

def render_products_page():
    require_login()
    inject_custom_css()
    render_sidebar()
    
    render_header("Kelola Produk", "Manajemen Inventaris Bahan Baku & Produk Jadi")
    
    # Ambil & Filter Data
    try:
        products = get_products_list()
    except Exception as e:
        st.error(f"⚠️ Gagal memuat daftar produk dari database: {str(e)}")
        st.info("Pastikan koneksi internet Anda aktif dan berkas konfigurasi .env sudah benar.")
        st.stop()
        
    # 1. Tombol Aksi (Kirim parameter list produk agar dialog dapat membaca)
    action_col1, action_col2, action_col3, spacing_col = st.columns([1.2, 1.2, 1.2, 3])
    with action_col1:
        if st.button("➕ Tambah Produk", type="primary", use_container_width=True):
            add_product_dialog()
    with action_col2:
        if st.button("✏️ Edit Produk", type="secondary", use_container_width=True):
            edit_product_dialog(products)
    with action_col3:
        if st.button("🗑️ Hapus Produk", type="secondary", use_container_width=True):
            delete_product_dialog(products)
            
    # 2. Form Pencarian & Filter
    filter_col1, filter_col2 = st.columns([2, 1])
    with filter_col1:
        search_query = st.text_input("🔍 Cari Produk berdasarkan nama...", placeholder="Masukkan nama bahan/produk...")
    with filter_col2:
        category_options = ["Semua Kategori"] + CATEGORIES
        selected_category = st.selectbox("📂 Filter Kategori", category_options)
        
    if products:
        df = pd.DataFrame(products)
        df['Status'] = df.apply(lambda r: '🔴 Hampir Habis' if r['stock'] <= r['minimum_stock'] else '🟢 Aman', axis=1)
        if 'image_url' not in df.columns:
            df['image_url'] = None
            
        if search_query:
            df = df[df['product_name'].str.contains(search_query, case=False, na=False)]
            
        if selected_category != "Semua Kategori":
            df = df[df['category'] == selected_category]
            
        if not df.empty:
            df_display = df[['image_url', 'product_name', 'category', 'stock', 'unit', 'minimum_stock', 'Status']].copy()
            df_display.columns = ['Foto', 'Nama Produk', 'Kategori', 'Stok Saat Ini', 'Satuan', 'Stok Minimal', 'Status']
            
            # Gunakan reusable table component
            render_table(
                df_display,
                column_config={
                    "Foto": st.column_config.ImageColumn("Foto", help="Foto Produk"),
                    "Nama Produk": st.column_config.TextColumn("Nama Produk", width="medium"),
                    "Kategori": st.column_config.TextColumn("Kategori"),
                    "Stok Saat Ini": st.column_config.NumberColumn("Stok Saat Ini", format="%.2f"),
                    "Satuan": st.column_config.TextColumn("Satuan"),
                    "Stok Minimal": st.column_config.NumberColumn("Stok Minimal", format="%.2f"),
                    "Status": st.column_config.TextColumn("Status")
                }
            )
            
            st.caption(f"Menampilkan **{len(df)}** dari total **{len(products)}** produk terdaftar.")
        else:
            st.info("Tidak ada produk yang cocok dengan pencarian / filter Anda.")
    else:
        st.info("Daftar inventaris kosong. Silakan klik tombol 'Tambah Produk' untuk menambahkan bahan baku pertama Anda.")

if __name__ == "__main__":
    render_products_page()
