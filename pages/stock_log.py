import streamlit as st
import pandas as pd
import datetime
import time
from utils.auth_guard import require_login
from components.header import render_header
from components.sidebar import render_sidebar
from components.table import render_table
from components.ui import inject_custom_css
from services.product_service import get_products_list
from services.stock_service import get_stock_logs, add_stock, reduce_stock, validate_stock, record_waste


# ── Dialog: Form Tambah Transaksi ─────────────────────────────────────────────
@st.dialog("➕ Tambah Transaksi Stok")
def tambah_transaksi_dialog(products):
    """
    Form dialog terpadu untuk pencatatan transaksi mutasi stok:
    - Stok Masuk (INBOUND): Penambahan persediaan bahan baku
    - Stok Keluar (OUTBOUND):
        * Stock Keluar: Kebutuhan operasional (mengurangi stok, catatan opsional)
        * Terbuang: Bahan rusak / kedaluwarsa / tidak layak (mengurangi stok, alasan wajib)
    """
    if not products:
        st.warning("Belum ada bahan baku yang terdaftar. Tambahkan produk terlebih dahulu di halaman Kelola Produk.")
        return

    # 1. Pilih Arah Transaksi Utama
    arah = st.radio(
        "Arah Transaksi",
        options=["📥 Stok Masuk", "📤 Stok Keluar"],
        horizontal=True,
        key="dialog_arah_transaksi"
    )
    is_inbound = arah.startswith("📥")

    # 2. Pilihan Jenis Stok Keluar jika memilih Stok Keluar
    if not is_inbound:
        st.markdown("**Pilihan Jenis Stok Keluar:**")
        jenis_keluar = st.radio(
            "Jenis Stok Keluar",
            options=["Stock Keluar", "Terbuang"],
            format_func=lambda x: "📦 Stock Keluar (Kebutuhan Operasional)" if x == "Stock Keluar" else "🗑️ Terbuang (Rusak / Kedaluwarsa / Tidak Layak)",
            horizontal=False,
            key="dialog_jenis_keluar"
        )
        is_waste = (jenis_keluar == "Terbuang")
        if is_waste:
            st.info("ℹ️ **Terbuang**: Bahan baku rusak, kedaluwarsa, atau tidak layak digunakan. Stok akan otomatis berkurang dan dicatat di Stock Log.")
        else:
            st.caption("ℹ️ **Stock Keluar**: Bahan baku digunakan untuk kebutuhan operasional dapur atau produksi.")
    else:
        is_waste = False

    st.divider()

    # 3. Pilih bahan baku
    products_sorted = sorted(products, key=lambda x: x["product_name"])
    product_names = [p["product_name"] for p in products_sorted]
    selected_name = st.selectbox("Bahan Baku *", product_names, key="dialog_prod_name")
    prod = next(p for p in products if p["product_name"] == selected_name)

    # Info stok saat ini
    stk_now = float(prod.get("stock", 0))
    stk_min = float(prod.get("minimum_stock", 0))
    unit = prod.get("unit", "")
    status_stk = "⚠️ Menipis" if stk_now <= stk_min else "🟢 Aman"
    st.caption(f"📦 Stok saat ini: **{stk_now:,.2f} {unit}** — Batas min: {stk_min:,.2f} {unit} — {status_stk}")

    # 4. Input jumlah & satuan
    action_label = "Masuk" if is_inbound else ("Terbuang" if is_waste else "Keluar")
    col_qty, col_unit = st.columns([3, 1])
    with col_qty:
        quantity = st.number_input(
            f"Jumlah Stok {action_label} *",
            min_value=0.01,
            value=1.0,
            step=0.5,
            format="%.2f",
            key="dialog_quantity"
        )
    with col_unit:
        st.text_input("Satuan", value=unit, disabled=True, key="dialog_unit")

    # 5. Tanggal Transaksi
    tanggal = st.date_input("Tanggal Transaksi *", value=datetime.date.today(), key="dialog_date")

    # 6. Catatan / Alasan (Opsional untuk Inbound & Stock Keluar, Wajib untuk Terbuang)
    if is_inbound:
        catatan_label = "Catatan / Keterangan (Opsional)"
        placeholder_txt = "Misal: Restock dari supplier, nomor nota..."
    elif is_waste:
        catatan_label = "Alasan Terbuang / Kerusakan * (Wajib)"
        placeholder_txt = "Misal: Daging berbau asam, cabai membusuk, expired..."
    else:
        catatan_label = "Catatan / Keterangan (Opsional)"
        placeholder_txt = "Misal: Kebutuhan operasional sate taichan shift pagi..."

    keterangan = st.text_input(
        catatan_label,
        placeholder=placeholder_txt,
        key="dialog_note"
    )

    st.divider()

    # 7. Tombol simpan
    submit_btn_text = (
        "💾 Simpan Stok Masuk" if is_inbound
        else ("🗑️ Simpan Bahan Terbuang" if is_waste else "💾 Simpan Stock Keluar")
    )

    if st.button(
        submit_btn_text,
        use_container_width=True,
        key="dialog_submit"
    ):
        # ── Validasi ──────────────────────────────────────────────────────
        if quantity <= 0:
            st.error("⚠️ Jumlah transaksi harus lebih besar dari 0.")
            return

        if not is_inbound:
            if not validate_stock(prod["id"], quantity):
                st.error(
                    f"⚠️ Stok tidak mencukupi! Stok **{prod['product_name']}** saat ini "
                    f"hanya **{stk_now:,.2f} {unit}**, tidak bisa dikurangi **{quantity:,.2f} {unit}**."
                )
                return

            if is_waste and not keterangan.strip():
                st.error("⚠️ Alasan bahan baku terbuang / rusak wajib diisi.")
                return

        # ── Proses Simpan Transaksi ───────────────────────────────────────
        now_time = datetime.datetime.now().time()
        created_at_str = datetime.datetime.combine(tanggal, now_time).strftime("%Y-%m-%d %H:%M:%S")
        user_id = st.session_state.get("user_id")

        try:
            if is_inbound:
                note_to_save = keterangan.strip() if keterangan.strip() else "Penambahan stok masuk"
                new_stock = add_stock(
                    product_id=prod["id"],
                    quantity=quantity,
                    note=note_to_save,
                    user_id=user_id,
                    date_str=created_at_str
                )
                st.success(
                    f"✅ **Stok Masuk** berhasil dicatat!\n\n"
                    f"**{prod['product_name']}** +{quantity:,.2f} {unit} → Stok baru: **{new_stock:,.2f} {unit}**"
                )
            elif is_waste:
                new_stock = record_waste(
                    product_id=prod["id"],
                    quantity=quantity,
                    reason=keterangan.strip(),
                    user_id=user_id,
                    date_str=created_at_str
                )
                st.success(
                    f"✅ **Bahan Terbuang** berhasil dicatat & stok dikurangi!\n\n"
                    f"**{prod['product_name']}** -{quantity:,.2f} {unit} → Sisa stok: **{new_stock:,.2f} {unit}**"
                )
            else:
                note_to_save = keterangan.strip() if keterangan.strip() else "Kebutuhan operasional"
                new_stock = reduce_stock(
                    product_id=prod["id"],
                    quantity=quantity,
                    note=note_to_save,
                    user_id=user_id,
                    date_str=created_at_str
                )
                st.success(
                    f"✅ **Stock Keluar (Operasional)** berhasil dicatat!\n\n"
                    f"**{prod['product_name']}** -{quantity:,.2f} {unit} → Sisa stok: **{new_stock:,.2f} {unit}**"
                )

            time.sleep(0.8)
            st.rerun()

        except ValueError as ve:
            st.error(f"⚠️ {str(ve)}")
        except Exception as e:
            st.error(f"⚠️ Terjadi kesalahan: {str(e)}")


# ── Halaman Utama Stock Log ────────────────────────────────────────────────────
def render_stock_log_page():
    require_login()
    inject_custom_css()
    render_sidebar()

    render_header("Stock Log", "Pencatatan & Riwayat Mutasi Stok Bahan Baku")

    # Ambil data
    try:
        stock_logs = get_stock_logs()
        products = get_products_list()
    except Exception as e:
        st.error(f"⚠️ Gagal memuat data dari database: {str(e)}")
        return

    # ── Baris Atas: tombol Tambah Transaksi ──────────────────────────────
    act_col, spacer = st.columns([1.8, 4.2])
    with act_col:
        if st.button("➕ Tambah Transaksi", use_container_width=True, key="btn_tambah_transaksi"):
            tambah_transaksi_dialog(products)

    st.markdown("---")

    # ── Ringkasan Cepat Mutasi Stok ──────────────────────────────────────
    total_in  = sum(float(l.get("quantity", 0)) for l in stock_logs if l.get("activity") == "INBOUND")
    total_out = sum(float(l.get("quantity", 0)) for l in stock_logs if l.get("activity") == "OUTBOUND")
    total_wa  = sum(float(l.get("quantity", 0)) for l in stock_logs if l.get("activity") == "WASTE")

    s1, s2, s3, s4 = st.columns(4)
    s1.metric("📋 Total Log", len(stock_logs))
    s2.metric("📥 Total Masuk", f"{total_in:,.2f}")
    s3.metric("📤 Total Keluar", f"{total_out:,.2f}")
    s4.metric("🗑️ Total Terbuang", f"{total_wa:,.2f}")

    st.markdown("---")

    # ── Filter ───────────────────────────────────────────────────────────
    st.subheader("🔍 Filter Riwayat Stok")

    filter_col1, filter_col2, filter_col3 = st.columns([1.4, 1, 1])
    with filter_col1:
        today = datetime.date.today()
        seven_days_ago = today - datetime.timedelta(days=7)
        date_range = st.date_input("Rentang Tanggal", value=(seven_days_ago, today))
    with filter_col2:
        activity_label_map = {
            "Semua Aktivitas": "Semua Aktivitas",
            "📥 Stok Masuk": "INBOUND",
            "📤 Stock Keluar": "OUTBOUND",
            "🗑️ Terbuang": "WASTE"
        }
        selected_activity_label = st.selectbox("Jenis Aktivitas", list(activity_label_map.keys()))
        selected_activity = activity_label_map[selected_activity_label]
    with filter_col3:
        product_options = ["Semua Produk"] + sorted(list(set([p["product_name"] for p in products])))
        selected_product = st.selectbox("Pilih Bahan Baku", product_options)

    search_query = st.text_input(
        "🔍 Cari (Nama Bahan, Catatan / Alasan, Admin)...",
        placeholder="Ketik kata kunci..."
    )

    # ── Filtering Data ───────────────────────────────────────────────────
    if not stock_logs:
        st.info("Belum ada riwayat mutasi stok. Klik **➕ Tambah Transaksi** untuk mencatat transaksi pertama.")
        return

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

        if log_dt:
            if start_date and log_dt < start_date:
                continue
            if end_date and log_dt > end_date:
                continue

        if selected_activity != "Semua Aktivitas" and log.get("activity") != selected_activity:
            continue

        if selected_product != "Semua Produk" and log.get("product_name") != selected_product:
            continue

        filtered_logs.append(log)

    # ── Render Tabel ─────────────────────────────────────────────────────
    if not filtered_logs:
        st.info("Tidak ada riwayat aktivitas stok yang cocok dengan kriteria filter Anda.")
        return

    df_logs = pd.DataFrame(filtered_logs)
    df_logs = df_logs.sort_values(by="created_at", ascending=False)

    # Pemetaan jenis transaksi
    activity_display_map = {
        "INBOUND": "📥 Stok Masuk",
        "OUTBOUND": "📤 Stock Keluar",
        "WASTE": "🗑️ Terbuang"
    }
    df_logs["Jenis Transaksi"] = df_logs["activity"].map(activity_display_map).fillna(df_logs["activity"])

    # Mapping satuan dari produk
    unit_map = {p["product_name"]: p.get("unit", "") for p in products}
    df_logs["Satuan"] = df_logs.apply(
        lambda r: r.get("unit") or unit_map.get(r.get("product_name"), "-"),
        axis=1
    )

    # Bersihkan keterangan/alasan
    def clean_note(val):
        if not val or pd.isna(val):
            return "-"
        val_str = str(val).strip()
        if val_str.startswith("WASTE: "):
            return val_str[7:].strip()
        return val_str

    df_logs["Catatan / Alasan"] = df_logs["note"].apply(clean_note)

    # Susun kolom tampilan sesuai kebutuhan
    df_display = df_logs[["created_at", "product_name", "Jenis Transaksi", "quantity", "Satuan", "Catatan / Alasan", "admin"]].copy()
    df_display.columns = ["Tanggal", "Nama Bahan", "Jenis Transaksi", "Jumlah", "Satuan", "Catatan / Alasan", "Admin"]

    # Filter pencarian teks
    if search_query:
        q = search_query.lower()
        mask = (
            df_display["Nama Bahan"].str.lower().str.contains(q, na=False) |
            df_display["Catatan / Alasan"].str.lower().str.contains(q, na=False) |
            df_display["Admin"].str.lower().str.contains(q, na=False)
        )
        df_display = df_display[mask]

    if df_display.empty:
        st.info("Tidak ada riwayat yang cocok dengan kata kunci pencarian Anda.")
        return

    render_table(
        df_display,
        column_config={
            "Tanggal":          st.column_config.TextColumn("Tanggal", width="medium"),
            "Nama Bahan":       st.column_config.TextColumn("Nama Bahan", width="medium"),
            "Jenis Transaksi":  st.column_config.TextColumn("Jenis Transaksi", width="small"),
            "Jumlah":           st.column_config.NumberColumn("Jumlah", format="%.2f"),
            "Satuan":           st.column_config.TextColumn("Satuan", width="small"),
            "Catatan / Alasan": st.column_config.TextColumn("Catatan / Alasan", width="large"),
            "Admin":            st.column_config.TextColumn("Admin", width="small"),
        }
    )

    st.caption(f"Menampilkan **{len(df_display)}** dari total **{len(stock_logs)}** catatan log stok.")

    # ── Ekspor CSV ───────────────────────────────────────────────────────
    csv_data = df_display.to_csv(index=False).encode("utf-8")
    col_exp1, col_exp2 = st.columns([4, 1.5])
    with col_exp2:
        st.download_button(
            label="📥 Ekspor CSV",
            data=csv_data,
            file_name=f"stock_log_{datetime.datetime.now().strftime('%Y%m%d_%H%M%S')}.csv",
            mime="text/csv",
            use_container_width=True,
            key="btn_export_csv"
        )


if __name__ == "__main__":
    render_stock_log_page()
