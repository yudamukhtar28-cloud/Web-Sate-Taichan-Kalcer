import streamlit as st
import pandas as pd
import time
from utils.auth_guard import require_login
from components.header import render_header
from components.sidebar import render_sidebar
from components.table import render_table
from components.ui import inject_custom_css
from services.product_service import get_products_list
from services.recipe_service import get_recipes, calculate_production_requirements
from services.stock_service import record_production

def render_production_calculator_page():
    require_login()
    inject_custom_css()
    render_sidebar()
    
    render_header("Kalkulator Produksi", "Kalkulator Estimasi Kebutuhan Bahan Baku Produksi Sate")
    
    try:
        products = get_products_list()
    except Exception as e:
        st.error(f"⚠️ Gagal memuat data produk: {str(e)}")
        return
        
    recipes = get_recipes()
    
    col_input, col_recipe = st.columns([1.5, 1])
    
    with col_input:
        st.subheader("🎯 Masukkan Target Produksi")
        
        targets = {}
        with st.container(border=True):
            for menu in recipes.keys():
                targets[menu] = st.number_input(
                    f"Jumlah Produksi {menu} (Porsi)", 
                    min_value=0, 
                    value=0, 
                    step=5,
                    help="1 Porsi = 10 Tusuk Sate"
                )
                
    with col_recipe:
        with st.container(border=True):
            st.subheader("🍢 Resep Acuan (Per 1 Porsi)")
            st.caption("Berikut adalah komposisi bahan baku (Bill of Materials) yang digunakan sebagai acuan perhitungan:")
            
            menus = list(recipes.keys())
            if menus:
                recipe_tabs = st.tabs([m.split(' (')[0] for m in menus])
                for idx, tab in enumerate(recipe_tabs):
                    with tab:
                        menu_name = menus[idx]
                        details = recipes[menu_name]
                        for ing, req in details.items():
                            st.markdown(f"- **{ing}**: {req['quantity']} {req['unit']}")

    has_target = any(qty > 0 for qty in targets.values())
    
    if has_target:
        st.subheader("📋 Hasil Analisis Kebutuhan Bahan")
        
        calculation_results, shortage_detected, total_needed = calculate_production_requirements(targets, recipes, products)
            
        df_calc = pd.DataFrame(calculation_results)
        df_display = df_calc[['Bahan Baku', 'Kebutuhan', 'Stok Gudang', 'Satuan', 'Kekurangan', 'Status']].copy()
        
        render_table(
            df_display,
            column_config={
                "Bahan Baku": st.column_config.TextColumn("Bahan Baku", width="medium"),
                "Kebutuhan": st.column_config.NumberColumn("Kebutuhan Total", format="%.2f"),
                "Stok Gudang": st.column_config.NumberColumn("Stok Gudang Saat Ini", format="%.2f"),
                "Satuan": st.column_config.TextColumn("Satuan"),
                "Kekurangan": st.column_config.NumberColumn("Defisit / Kekurangan", format="%.2f"),
                "Status": st.column_config.TextColumn("Status")
            }
        )
        
        if shortage_detected:
            st.error("⚠️ **Produksi Terhambat!**\n\nStok di gudang tidak mencukupi untuk memenuhi target produksi ini. Silakan lakukan penambahan stok (Inbound) bahan baku yang kurang terlebih dahulu atau turunkan target produksi.")
            st.button("Konfirmasi Produksi & Potong Stok", disabled=True, key="btn_confirm_prod_disabled", use_container_width=True)
        else:
            st.success("🟢 **Siap Berproduksi!**\n\nSeluruh bahan baku di gudang dalam keadaan **cukup**. Tekan tombol di bawah untuk memotong stok bahan baku dan mencatat penambahan produk sate jadi secara otomatis.")
            
            confirm_prod_btn = st.button("Konfirmasi Produksi & Potong Stok Gudang", key="btn_confirm_prod_active", type="primary", use_container_width=True)
            
            if confirm_prod_btn:
                ingredient_cuts = []
                for calc in calculation_results:
                    matching_prod = next((p for p in products if p["product_name"] == calc["Bahan Baku"]), None)
                    if matching_prod:
                        ingredient_cuts.append({
                            "product_id": matching_prod["id"],
                            "quantity": calc["Kebutuhan"]
                        })

                menu_mapping = {
                    "Sate Taichan Dada (1 Porsi / 10 Tusuk)": "Sate Taichan Dada (Tusuk)",
                    "Sate Taichan Paha (1 Porsi / 10 Tusuk)": "Sate Taichan Paha (Tusuk)",
                    "Sate Taichan Kulit (1 Porsi / 10 Tusuk)": "Sate Taichan Kulit (Tusuk)"
                }
                
                finished_additions = []
                production_summary = []
                for menu, qty in targets.items():
                    if qty > 0:
                        prod_name = menu_mapping.get(menu, f"{menu.split(' (')[0]} (Tusuk)")
                        skewers_count = qty * 10.0
                        finished_additions.append({
                            "product_name": prod_name,
                            "quantity": skewers_count,
                            "porsi": qty
                        })
                        production_summary.append(f"{skewers_count} tusuk {prod_name}")
                
                try:
                    user_id = st.session_state.get("user_id")
                    record_production(ingredient_cuts, finished_additions, user_id=user_id)
                    summary_text = ", ".join(production_summary)
                    st.success(f"🎉 Sukses mengonfirmasi produksi! Stok bahan baku dipotong dan produk sate jadi ditambahkan: **{summary_text}**.")
                    time.sleep(2.0)
                    st.rerun()
                except Exception as e:
                    st.error(f"⚠️ Terjadi kesalahan saat memproses produksi: {str(e)}")
    else:
        st.info("Silakan masukkan target produksi porsi sate pada form di atas untuk memulai analisis estimasi kebutuhan bahan baku.")

if __name__ == "__main__":
    render_production_calculator_page()
