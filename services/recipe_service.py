import streamlit as st
from config.settings import DUMMY_RECIPES

def get_recipes() -> dict:
    """
    Mengambil data resep (Bill of Materials) dari Supabase jika mode database aktif,
    atau mengembalikan DUMMY_RECIPES jika dalam Mode Demo atau database belum berisi data resep.
    """
    is_demo = st.session_state.get("is_demo", True)
    if not is_demo:
        try:
            from services.db_service import fetch_recipes
            db_recipes = fetch_recipes()
            if db_recipes:
                return db_recipes
        except Exception:
            pass
            
    return DUMMY_RECIPES

def calculate_production_requirements(targets: dict, recipes: dict, products: list) -> tuple:
    """
    Menghitung total kebutuhan bahan baku berdasarkan target porsi dan resep,
    serta membandingkan dengan stok produk gudang saat ini.
    Mengembalikan (calculation_results, shortage_detected, total_needed).
    """
    total_needed = {}
    for menu, qty in targets.items():
        if qty > 0:
            recipe = recipes.get(menu, {})
            for ingredient, req in recipe.items():
                subtotal = qty * req["quantity"]
                unit = req["unit"]
                if ingredient not in total_needed:
                    total_needed[ingredient] = {"quantity": 0.0, "unit": unit}
                total_needed[ingredient]["quantity"] += subtotal

    calculation_results = []
    shortage_detected = False

    for ingredient, req_data in total_needed.items():
        needed = req_data["quantity"]
        unit = req_data["unit"]

        matching_prod = next((p for p in products if p["product_name"] == ingredient), None)
        current_stock = matching_prod["stock"] if matching_prod else 0.0
        prod_id = matching_prod["id"] if matching_prod else None

        shortage = max(0.0, needed - current_stock)
        is_sufficient = current_stock >= needed
        status_text = "🟢 Cukup" if is_sufficient else "🔴 Kurang"

        if not is_sufficient:
            shortage_detected = True

        calculation_results.append({
            "product_id": prod_id,
            "Bahan Baku": ingredient,
            "Kebutuhan": needed,
            "Stok Gudang": current_stock,
            "Satuan": unit,
            "Kekurangan": shortage,
            "Status": status_text
        })

    return calculation_results, shortage_detected, total_needed
