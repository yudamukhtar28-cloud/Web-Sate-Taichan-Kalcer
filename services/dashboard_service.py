import streamlit as st
import datetime
from services.db_service import fetch_products, fetch_stock_logs, fetch_waste_logs

def get_dashboard_raw_data():
    """
    Mengambil data mentah (products, stock_logs, waste_logs) untuk dashboard.
    Mendukung mode demo secara transparan menggunakan st.session_state jika is_demo = True,
    atau secara riil menggunakan Supabase jika is_demo = False.
    """
    is_demo = st.session_state.get("is_demo", True)
    
    if not is_demo:
        try:
            products = fetch_products()
            stock_logs = fetch_stock_logs()
            waste_logs = fetch_waste_logs()
        except Exception as e:
            # Re-raise clean error so that dashboard UI can catch and display it
            raise RuntimeError(str(e))
    else:
        products = st.session_state.get("products", [])
        stock_logs = st.session_state.get("stock_logs", [])
        waste_logs = st.session_state.get("waste", [])
        
    return products, stock_logs, waste_logs

def calculate_dashboard_metrics(products, stock_logs):
    """
    Menghitung semua statistik ringkasan metrik yang diperlukan oleh Dashboard.
    """
    total_products = len(products)
    total_stock = sum(p["stock"] for p in products)
    
    # Menentukan barang hampir habis (stok <= minimum_stock)
    low_stock_items = [p for p in products if p["stock"] <= p["minimum_stock"]]
    total_low_stock = len(low_stock_items)
    
    # Hitung volume log aktivitas hari ini
    today_str = datetime.datetime.now().strftime("%Y-%m-%d")
    today_activities = sum(1 for log in stock_logs if log["created_at"].startswith(today_str))
    
    return {
        "total_products": total_products,
        "total_stock": total_stock,
        "total_low_stock": total_low_stock,
        "today_activities": today_activities,
        "low_stock_items": low_stock_items
    }
