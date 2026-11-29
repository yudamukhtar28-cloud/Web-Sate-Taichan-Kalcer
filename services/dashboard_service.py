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

def calculate_dashboard_metrics(products, stock_logs, waste_logs=None):
    """
    Menghitung semua statistik ringkasan metrik yang diperlukan oleh Dashboard:
    - Total Bahan
    - Stok Aman (stock > minimum_stock)
    - Menipis (0 < stock <= minimum_stock)
    - Restock (stok <= minimum_stock atau habis)
    - Total Waste (volume & frekuensi)
    - Total IN, OUT, WASTE (volume & transaksi)
    """
    if waste_logs is None:
        waste_logs = []
        
    total_products = len(products)
    total_stock = sum(float(p.get("stock", 0)) for p in products)
    
    # Kategori status stok
    safe_stock_items = [p for p in products if float(p.get("stock", 0)) > float(p.get("minimum_stock", 0))]
    low_stock_items = [p for p in products if float(p.get("stock", 0)) <= float(p.get("minimum_stock", 0))]
    critically_low_items = [p for p in products if 0 < float(p.get("stock", 0)) <= float(p.get("minimum_stock", 0))]
    out_of_stock_items = [p for p in products if float(p.get("stock", 0)) <= 0]
    
    safe_stock_count = len(safe_stock_items)
    low_stock_count = len(critically_low_items)
    out_of_stock_count = len(out_of_stock_items)
    restock_needed_count = len(low_stock_items)
    total_low_stock = restock_needed_count
    
    # Hitung ringkasan transaksi pergerakan stok dari stock_logs
    total_inbound_qty = sum(float(log.get("quantity", 0)) for log in stock_logs if log.get("activity") == "INBOUND")
    total_inbound_count = sum(1 for log in stock_logs if log.get("activity") == "INBOUND")
    
    total_outbound_qty = sum(float(log.get("quantity", 0)) for log in stock_logs if log.get("activity") == "OUTBOUND")
    total_outbound_count = sum(1 for log in stock_logs if log.get("activity") == "OUTBOUND")
    
    # Hitung total waste (prioritaskan waste_logs, fallback ke stock_logs activity WASTE jika waste_logs kosong)
    if waste_logs:
        total_waste_qty = sum(float(w.get("quantity", 0)) for w in waste_logs)
        total_waste_count = len(waste_logs)
    else:
        waste_from_logs = [log for log in stock_logs if log.get("activity") == "WASTE"]
        total_waste_qty = sum(float(log.get("quantity", 0)) for log in waste_from_logs)
        total_waste_count = len(waste_from_logs)
    
    # Hitung volume log aktivitas hari ini
    today_str = datetime.datetime.now().strftime("%Y-%m-%d")
    today_activities = sum(1 for log in stock_logs if str(log.get("created_at", "")).startswith(today_str))
    
    # Urutkan low stock items berdasarkan defisit stok terbesar
    sorted_low_stock = sorted(
        low_stock_items,
        key=lambda p: float(p.get("stock", 0)) - float(p.get("minimum_stock", 0))
    )
    
    return {
        "total_products": total_products,
        "total_stock": total_stock,
        "safe_stock_count": safe_stock_count,
        "low_stock_count": low_stock_count,
        "out_of_stock_count": out_of_stock_count,
        "restock_needed_count": restock_needed_count,
        "total_low_stock": total_low_stock,
        "low_stock_items": sorted_low_stock,
        "safe_stock_items": safe_stock_items,
        "today_activities": today_activities,
        "total_inbound_qty": total_inbound_qty,
        "total_inbound_count": total_inbound_count,
        "total_outbound_qty": total_outbound_qty,
        "total_outbound_count": total_outbound_count,
        "total_waste_qty": total_waste_qty,
        "total_waste_count": total_waste_count,
    }

