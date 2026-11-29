import streamlit as st
import pandas as pd
import datetime
from utils.auth_guard import require_login
from components.header import render_header
from components.metric_card import render_metric_card
from components.sidebar import render_sidebar
from components.table import render_table
from components.ui import inject_custom_css, status_badge, render_section_header, render_empty_state
import importlib
import services.dashboard_service
importlib.reload(services.dashboard_service)
from services.dashboard_service import get_dashboard_raw_data, calculate_dashboard_metrics

def render_dashboard():
    # 1. Proteksi Halaman: Wajib login
    require_login()
    
    # 2. Suntikkan CSS kustom & Render sidebar kustom
    inject_custom_css()
    render_sidebar()
    
    # 3. Header Dashboard
    render_header("Dashboard Persediaan", "Monitoring Stok Bahan Baku Sate Taichan Kalcer")
    
    # 4. Ambil data dari service (Supabase atau Session State)
    try:
        products, stock_logs, waste_logs = get_dashboard_raw_data()
    except Exception as e:
        st.error(f"⚠️ Gagal menghubungkan ke database: {str(e)}")
        st.info("Pastikan konfigurasi berkas '.env' Anda benar dan koneksi database aktif.")
        st.stop()
        
    # 5. Hitung metrik ringkasan dengan fallback kompatibilitas penuh
    try:
        metrics = calculate_dashboard_metrics(products, stock_logs, waste_logs)
    except TypeError:
        # Fallback jika modul lama masih ada di memori runner
        metrics = calculate_dashboard_metrics(products, stock_logs)

    # Pastikan seluruh kunci statistik terdefinisi secara aman
    safe_stock = [p for p in products if float(p.get("stock", 0)) > float(p.get("minimum_stock", 0))]
    low_stock = [p for p in products if 0 < float(p.get("stock", 0)) <= float(p.get("minimum_stock", 0))]
    restock_needed = [p for p in products if float(p.get("stock", 0)) <= float(p.get("minimum_stock", 0))]
    waste_qty = sum(float(w.get("quantity", 0)) for w in waste_logs) if waste_logs else sum(float(l.get("quantity", 0)) for l in stock_logs if l.get("activity") == "WASTE")
    waste_cnt = len(waste_logs) if waste_logs else sum(1 for l in stock_logs if l.get("activity") == "WASTE")
    inbound_qty = sum(float(l.get("quantity", 0)) for l in stock_logs if l.get("activity") == "INBOUND")
    inbound_cnt = sum(1 for l in stock_logs if l.get("activity") == "INBOUND")
    outbound_qty = sum(float(l.get("quantity", 0)) for l in stock_logs if l.get("activity") == "OUTBOUND")
    outbound_cnt = sum(1 for l in stock_logs if l.get("activity") == "OUTBOUND")

    metrics.setdefault("total_products", len(products))
    metrics.setdefault("safe_stock_count", len(safe_stock))
    metrics.setdefault("low_stock_count", len(low_stock))
    metrics.setdefault("restock_needed_count", len(restock_needed))
    metrics.setdefault("total_waste_qty", waste_qty)
    metrics.setdefault("total_waste_count", waste_cnt)
    metrics.setdefault("total_inbound_qty", inbound_qty)
    metrics.setdefault("total_inbound_count", inbound_cnt)
    metrics.setdefault("total_outbound_qty", outbound_qty)
    metrics.setdefault("total_outbound_count", outbound_cnt)
    metrics.setdefault("low_stock_items", restock_needed)

    # 6. KPI CARDS (Total Bahan, Stok Aman, Menipis, Restock, Waste)
    render_section_header("📌 Status Utama Persediaan", "Ringkasan kesehatan persediaan bahan baku secara real-time", badge="5 Parameter Kunci")
    kpi1, kpi2, kpi3, kpi4, kpi5 = st.columns(5)
    
    with kpi1:
        render_metric_card(
            "Total Bahan",
            f"{metrics['total_products']}",
            "📦",
            delta=f"{metrics['total_products']} Item Terdaftar"
        )
    with kpi2:
        render_metric_card(
            "Stok Aman",
            f"{metrics['safe_stock_count']}",
            "🟢",
            delta="Di atas batas min",
            delta_type="normal"
        )
    with kpi3:
        delta_menipis = f"{metrics['low_stock_count']} Bahan" if metrics['low_stock_count'] > 0 else "Nol bahan"
        delta_type_menipis = "danger" if metrics['low_stock_count'] > 0 else "off"
        render_metric_card(
            "Menipis",
            f"{metrics['low_stock_count']}",
            "⚠️",
            delta=delta_menipis,
            delta_type=delta_type_menipis
        )
    with kpi4:
        delta_restock = f"{metrics['restock_needed_count']} Perlu Order" if metrics['restock_needed_count'] > 0 else "Stok Cukup"
        delta_type_restock = "danger" if metrics['restock_needed_count'] > 0 else "normal"
        render_metric_card(
            "Restock",
            f"{metrics['restock_needed_count']}",
            "🚨",
            delta=delta_restock,
            delta_type=delta_type_restock
        )
    with kpi5:
        delta_waste = f"{metrics['total_waste_count']} Catatan" if metrics['total_waste_count'] > 0 else "Bersih"
        delta_type_waste = "danger" if metrics['total_waste_qty'] > 0 else "off"
        render_metric_card(
            "Waste",
            f"{metrics['total_waste_qty']:,.1f}",
            "🗑️",
            delta=delta_waste,
            delta_type=delta_type_waste
        )

    st.markdown("---")

    # 7. RINGKASAN: TOTAL IN, OUT, WASTE
    render_section_header("📊 Ringkasan Mutasi Stok", "Akumulasi volume pergerakan bahan masuk, pemakaian, dan waste", badge="Audit Mutasi")
    r_col1, r_col2, r_col3 = st.columns(3)
    with r_col1:
        with st.container(border=True):
            st.markdown("""
            <div style="display: flex; align-items: center; gap: 8px; margin-bottom: 6px;">
                <span style="background: #EAEFE8; color: #234735; padding: 2px 8px; border-radius: 6px; font-size: 0.75rem; font-weight: 700;">INBOUND</span>
                <span style="font-size: 0.88rem; font-weight: 700; color: #234735;">Stok Masuk Gudang</span>
            </div>
            """, unsafe_allow_html=True)
            st.metric(
                label="Total Volume Bahan Masuk",
                value=f"{metrics['total_inbound_qty']:,.2f}",
                delta=f"{metrics['total_inbound_count']} Transaksi Masuk",
                delta_color="normal"
            )
    with r_col2:
        with st.container(border=True):
            st.markdown("""
            <div style="display: flex; align-items: center; gap: 8px; margin-bottom: 6px;">
                <span style="background: #EAEFE8; color: #344E41; padding: 2px 8px; border-radius: 6px; font-size: 0.75rem; font-weight: 700;">OUTBOUND</span>
                <span style="font-size: 0.88rem; font-weight: 700; color: #344E41;">Pemakaian Dapur</span>
            </div>
            """, unsafe_allow_html=True)
            st.metric(
                label="Total Volume Bahan Digunakan",
                value=f"{metrics['total_outbound_qty']:,.2f}",
                delta=f"{metrics['total_outbound_count']} Transaksi Keluar",
                delta_color="inverse"
            )
    with r_col3:
        with st.container(border=True):
            st.markdown("""
            <div style="display: flex; align-items: center; gap: 8px; margin-bottom: 6px;">
                <span style="background: #FDF3F2; color: #D96C63; padding: 2px 8px; border-radius: 6px; font-size: 0.75rem; font-weight: 700;">WASTE</span>
                <span style="font-size: 0.88rem; font-weight: 700; color: #D96C63;">Bahan Terbuang / Rusak</span>
            </div>
            """, unsafe_allow_html=True)
            st.metric(
                label="Total Volume Bahan Terbuang",
                value=f"{metrics['total_waste_qty']:,.2f}",
                delta=f"{metrics['total_waste_count']} Catatan Kerusakan",
                delta_color="inverse" if metrics['total_waste_qty'] > 0 else "off"
            )

    st.markdown("---")

    # 8. PANEL "PERLU PERHATIAN" (Stok Rendah dan Waste)
    render_section_header("⚡ Panel Perlu Perhatian", "Deteksi cepat bahan menipis dan insiden bahan rusak", badge="Prioritas Operasional")
    p_col1, p_col2 = st.columns(2)
    
    with p_col1:
        with st.container(border=True):
            st.markdown("""
            <div style="display: flex; align-items: center; gap: 8px; margin-bottom: 8px;">
                <span style="font-size: 1.1rem;">⚠️</span>
                <strong style="color: #234735; font-size: 0.98rem;">Bahan Stok Rendah & Perlu Restock</strong>
            </div>
            """, unsafe_allow_html=True)
            if metrics["low_stock_items"]:
                st.caption("Bahan-bahan di bawah ini sudah mencapai atau berada di bawah batas minimum:")
                for item in metrics["low_stock_items"]:
                    curr_stock = float(item.get("stock", 0))
                    min_stock = float(item.get("minimum_stock", 0))
                    unit = item.get("unit", "")
                    deficit = min_stock - curr_stock
                    
                    if curr_stock <= 0:
                        status_str = "🔴 **HABIS (0)**"
                        info_text = f"Defisit: **{abs(deficit):.1f} {unit}** — Segera Restock!"
                    else:
                        status_str = "⚠️ **MENIPIS**"
                        info_text = f"Defisit: **{abs(deficit):.1f} {unit}** dari batas min ({min_stock:.1f} {unit})"
                        
                    with st.container(border=True):
                        c_a, c_b = st.columns([3, 2])
                        with c_a:
                            st.markdown(f"**{item.get('product_name')}** ({item.get('category', 'Bahan')})")
                            st.caption(info_text)
                        with c_b:
                            st.markdown(f"Stok: **{curr_stock:.1f}** / Min: **{min_stock:.1f}** {unit}")
                            st.markdown(status_str)
            else:
                render_empty_state("✅", "Semua Stok Aman", "Seluruh persediaan bahan baku berada di atas batas minimum. Tidak ada defisit stok.")

    with p_col2:
        with st.container(border=True):
            st.markdown("""
            <div style="display: flex; align-items: center; gap: 8px; margin-bottom: 8px;">
                <span style="font-size: 1.1rem;">🗑️</span>
                <strong style="color: #234735; font-size: 0.98rem;">Catatan Waste & Bahan Rusak</strong>
            </div>
            """, unsafe_allow_html=True)
            if waste_logs:
                sorted_waste = sorted(waste_logs, key=lambda x: str(x.get("created_at", "")), reverse=True)[:5]
                st.caption("Catatan bahan baku terbuang atau rusak terbaru:")
                for w in sorted_waste:
                    w_qty = float(w.get("quantity", 0))
                    w_prod = w.get("product_name", "N/A")
                    w_reason = w.get("reason", "Tidak ada keterangan")
                    w_date = str(w.get("created_at", "")).split(" ")[0]
                    
                    with st.container(border=True):
                        wc1, wc2 = st.columns([3, 1.8])
                        with wc1:
                            st.markdown(f"**{w_prod}**")
                            st.caption(f"Alasan: {w_reason}")
                        with wc2:
                            st.markdown(f"🔴 Terbuang: **{w_qty:.2f}**")
                            st.caption(f"📅 {w_date}")
            else:
                render_empty_state("🌿", "Nihil Bahan Rusak", "Belum ada laporan bahan baku terbuang atau rusak (waste) yang tercatat.")

    st.markdown("---")

    # 9. TABEL STATUS PERSEDIAAN (Bahan, Stok, Minimum, Satuan, Status)
    render_section_header("📋 Tabel Status Persediaan", "Monitoring tingkat ketersediaan seluruh bahan baku terdaftar", badge=f"{len(products)} Bahan Terdaftar")
    if products:
        # Siapkan data tabel
        table_rows = []
        for p in products:
            c_stock = float(p.get("stock", 0))
            m_stock = float(p.get("minimum_stock", 0))
            unit = p.get("unit", "")
            
            if c_stock <= 0:
                status_label = "🔴 Habis (Restock Segera)"
            elif c_stock <= m_stock:
                status_label = "⚠️ Menipis (Perlu Restock)"
            else:
                status_label = "🟢 Aman"
                
            table_rows.append({
                "Bahan": p.get("product_name", ""),
                "Kategori": p.get("category", "Bahan Baku"),
                "Stok": c_stock,
                "Minimum": m_stock,
                "Satuan": unit,
                "Status": status_label
            })
            
        df_status = pd.DataFrame(table_rows)
        
        # Filter interaktif untuk memudahkan pencarian bahan
        search_filter_col1, search_filter_col2 = st.columns([2, 1])
        with search_filter_col1:
            search_query = st.text_input("🔍 Cari Bahan Baku...", placeholder="Ketik nama bahan...")
        with search_filter_col2:
            status_filter_options = ["Semua Status", "🔴 Habis", "⚠️ Menipis", "🟢 Aman"]
            status_filter = st.selectbox("Filter Status", status_filter_options)
            
        if search_query:
            df_status = df_status[df_status["Bahan"].str.contains(search_query, case=False, na=False)]
            
        if status_filter != "Semua Status":
            filter_key = status_filter.split(" ")[1] # Habis, Menipis, Aman
            df_status = df_status[df_status["Status"].str.contains(filter_key, case=False, na=False)]
            
        if not df_status.empty:
            render_table(
                df_status,
                column_config={
                    "Bahan": st.column_config.TextColumn("Bahan", width="medium"),
                    "Kategori": st.column_config.TextColumn("Kategori", width="small"),
                    "Stok": st.column_config.NumberColumn("Stok", format="%.2f"),
                    "Minimum": st.column_config.NumberColumn("Minimum", format="%.2f"),
                    "Satuan": st.column_config.TextColumn("Satuan", width="small"),
                    "Status": st.column_config.TextColumn("Status", width="medium")
                }
            )
            st.caption(f"Menampilkan **{len(df_status)}** dari total **{len(products)}** bahan baku.")
        else:
            render_empty_state("🔍", "Bahan Tidak Ditemukan", "Tidak ada bahan baku yang cocok dengan kata kunci atau filter status yang dipilih.")
    else:
        render_empty_state("📦", "Persediaan Masih Kosong", "Belum ada data bahan baku dalam persediaan. Tambahkan produk di menu Kelola Produk.")

    st.markdown("---")

    # 10. AKTIVITAS STOK TERBARU (IN / OUT / WASTE)
    render_section_header("🕒 Aktivitas Stok Terbaru", "Riwayat 10 transaksi mutasi persediaan terakhir (IN / OUT / WASTE)", badge="Live Feed")
    if stock_logs:
        sorted_logs = sorted(stock_logs, key=lambda x: str(x.get("created_at", "")), reverse=True)[:10]
        
        log_rows = []
        for log in sorted_logs:
            act = log.get("activity", "")
            if act == "INBOUND":
                act_display = "📥 IN"
            elif act == "OUTBOUND":
                act_display = "📤 OUT"
            elif act == "WASTE":
                act_display = "🗑️ WASTE"
            else:
                act_display = act
                
            log_rows.append({
                "Waktu": log.get("created_at", ""),
                "Aktivitas": act_display,
                "Bahan": log.get("product_name", "N/A"),
                "Jumlah": float(log.get("quantity", 0)),
                "Catatan": log.get("note") or "Tidak ada catatan",
                "Admin": log.get("admin", "Admin")
            })
            
        df_recent_logs = pd.DataFrame(log_rows)
        render_table(
            df_recent_logs,
            column_config={
                "Waktu": st.column_config.TextColumn("Waktu", width="medium"),
                "Aktivitas": st.column_config.TextColumn("Aktivitas", width="small"),
                "Bahan": st.column_config.TextColumn("Bahan", width="medium"),
                "Jumlah": st.column_config.NumberColumn("Jumlah", format="%.2f"),
                "Catatan": st.column_config.TextColumn("Catatan", width="large"),
                "Admin": st.column_config.TextColumn("Admin", width="small")
            }
        )
    else:
        render_empty_state("📋", "Belum Ada Aktivitas", "Belum ada riwayat aktivitas stok (IN/OUT/WASTE) yang tercatat dalam sistem.")

if __name__ == "__main__":
    render_dashboard()

