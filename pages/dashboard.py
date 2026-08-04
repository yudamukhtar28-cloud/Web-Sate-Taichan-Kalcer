import streamlit as st
import pandas as pd
import plotly.express as px
import datetime
from utils.auth_guard import require_login
from components.header import render_header
from components.metric_card import render_metric_card
from components.sidebar import render_sidebar
from components.ui import inject_custom_css, status_badge

def render_dashboard():
    # Proteksi Halaman: Wajib login
    require_login()
    
    # Suntikkan CSS kustom & Render sidebar kustom
    inject_custom_css()
    render_sidebar()
    
    # Render Header Page
    render_header("Dashboard", "Statistik & Ringkasan Aktivitas Stok")
    
    # Ambil data melalui dashboard_service untuk memisahkan UI dengan kueri
    from services.dashboard_service import get_dashboard_raw_data, calculate_dashboard_metrics
    try:
        products, stock_logs, waste_logs = get_dashboard_raw_data()
    except Exception as e:
        st.error(f"⚠️ Gagal menghubungkan ke database: {str(e)}")
        st.info("Pastikan konfigurasi berkas '.env' Anda benar dan koneksi internet Anda stabil.")
        st.stop()
        
    # Hitung Metrik melalui dashboard_service
    metrics = calculate_dashboard_metrics(products, stock_logs)
    total_products = metrics["total_products"]
    total_stock = metrics["total_stock"]
    total_low_stock = metrics["total_low_stock"]
    today_activities = metrics["today_activities"]
    low_stock_items = metrics["low_stock_items"]

    # 2. Render Metric Cards (Menggunakan Native Streamlit st.metric)
    col1, col2, col3, col4 = st.columns(4)
    with col1:
        render_metric_card("Total Produk", f"{total_products}", "📦")
    with col2:
        render_metric_card("Total Stok", f"{total_stock:,.1f}", "📊")
    with col3:
        delta_type = "danger" if total_low_stock > 0 else "normal"
        render_metric_card(
            "Stok Menipis", 
            f"{total_low_stock}", 
            "⚠️", 
            delta=f"{total_low_stock} Produk" if total_low_stock > 0 else "Aman",
            delta_type=delta_type
        )
    with col4:
        render_metric_card("Aktivitas Hari Ini", f"{today_activities}", "📋")

    # 3. Peringatan Stok Menipis (Native Alert Banner)
    if low_stock_items:
        st.warning("⚠️ **Peringatan: Stok Bahan Baku Menipis!**\n\nBeberapa bahan baku berada di bawah batas minimum stok. Segera lakukan penambahan stok (Inbound):")
        cols = st.columns(min(len(low_stock_items), 4))
        for i, item in enumerate(low_stock_items):
            with cols[i % len(cols)]:
                with st.container(border=True):
                    st.markdown(f"**{item['product_name']}**")
                    st.markdown(f"🔴 Stok: **{item['stock']}** {item['unit']}")
                    st.caption(f"Min: {item['minimum_stock']}")

    # 4. Bagian Konten Utama (2 Kolom Layout: Kiri Chart, Kanan Feed Aktivitas)
    left_col, right_col = st.columns([1.6, 1])
    
    with left_col:
        # A. Grafik Perubahan Stok
        st.subheader("📈 Grafik Perubahan Stok (Inbound vs Outbound)")
        if stock_logs:
            df_logs = pd.DataFrame(stock_logs)
            df_logs['Tanggal'] = df_logs['created_at'].str.split(' ').str[0]
            
            # Kelompokkan jumlah log berdasarkan tanggal dan aktivitas
            df_change = df_logs.groupby(['Tanggal', 'activity'])['quantity'].sum().reset_index()
            
            fig_change = px.line(
                df_change,
                x='Tanggal',
                y='quantity',
                color='activity',
                markers=True,
                color_discrete_map={'INBOUND': '#2E7D32', 'OUTBOUND': '#C62828', 'WASTE': '#FBC02D'},
                labels={'activity': 'Jenis Transaksi', 'quantity': 'Jumlah Volume'}
            )
            fig_change.update_layout(
                plot_bgcolor='rgba(0,0,0,0)',
                paper_bgcolor='rgba(0,0,0,0)',
                font_family='Outfit',
                margin=dict(l=0, r=0, t=10, b=0),
                xaxis=dict(showgrid=False),
                yaxis=dict(gridcolor='#F1F5F9')
            )
            st.plotly_chart(fig_change, use_container_width=True)
        else:
            st.info("Belum ada data riwayat stok untuk menampilkan grafik perubahan stok.")
            
        # B. Grafik Waste
        st.subheader("🗑️ Grafik Bahan Terbuang (Waste)")
        if waste_logs:
            df_waste = pd.DataFrame(waste_logs)
            df_waste_summary = df_waste.groupby('product_name')['quantity'].sum().reset_index()
            
            fig_waste = px.bar(
                df_waste_summary,
                x='product_name',
                y='quantity',
                color_discrete_sequence=['#FBC02D'],
                labels={'product_name': 'Bahan Baku', 'quantity': 'Jumlah Terbuang'}
            )
            fig_waste.update_layout(
                plot_bgcolor='rgba(0,0,0,0)',
                paper_bgcolor='rgba(0,0,0,0)',
                font_family='Outfit',
                margin=dict(l=0, r=0, t=10, b=0),
                xaxis=dict(showgrid=False),
                yaxis=dict(gridcolor='#F1F5F9')
            )
            st.plotly_chart(fig_waste, use_container_width=True)
        else:
            st.info("Belum ada data waste untuk menampilkan grafik waste.")
            
    with right_col:
        st.subheader("🕒 Aktivitas Terbaru")
        if stock_logs:
            recent_logs = sorted(stock_logs, key=lambda x: x["created_at"], reverse=True)[:6]
            
            for log in recent_logs:
                act_badge = ""
                if log["activity"] == "INBOUND":
                    act_badge = status_badge("IN", "success")
                elif log["activity"] == "OUTBOUND":
                    act_badge = status_badge("OUT", "danger")
                else:
                    act_badge = status_badge("WASTE", "warning")
                    
                try:
                    dt = datetime.datetime.strptime(log["created_at"], "%Y-%m-%d %H:%M:%S")
                    time_display = dt.strftime("%d %b - %H:%M")
                except Exception:
                    time_display = log["created_at"]
                
                with st.container(border=True):
                    c1, c2 = st.columns([2.5, 1.5])
                    with c1:
                        st.markdown(f"**{log['product_name']}**")
                        st.caption(log['note'] or 'Tidak ada catatan')
                    with c2:
                        st.markdown(f"**{log['quantity']}** {act_badge}")
                        st.caption(time_display)
        else:
            st.info("Belum ada riwayat aktivitas stok.")

if __name__ == "__main__":
    render_dashboard()
