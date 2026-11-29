import streamlit as st
import datetime
import uuid
from database.connection import get_supabase_client

def add_stock(product_id: str, quantity: float, note: str, user_id: str, date_str: str = None) -> float:
    """
    Menambah stok produk ke database (Inbound).
    Mencatat riwayat transaksi ke tabel stock_log.
    """
    if quantity <= 0:
        raise ValueError("Jumlah penambahan stok harus lebih besar dari 0.")

    is_demo = st.session_state.get("is_demo", True)
    
    if is_demo:
        products = st.session_state.get("products", [])
        prod = next((p for p in products if p["id"] == product_id), None)
        if not prod:
            raise ValueError("Produk tidak ditemukan di database.")
            
        prod["stock"] += quantity
        new_stock = prod["stock"]
        
        # Format tanggal transaksi
        created_at_str = date_str if date_str else datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        note_clean = note.strip() if (note and isinstance(note, str) and note.strip()) else "Penambahan stok masuk"
        
        # Tambah ke log
        new_log = {
            "id": str(uuid.uuid4()),
            "created_at": created_at_str,
            "product_id": product_id,
            "product_name": prod["product_name"],
            "unit": prod.get("unit", ""),
            "activity": "INBOUND",
            "quantity": quantity,
            "admin": st.session_state.get("full_name", "Admin"),
            "note": note_clean
        }
        st.session_state["stock_logs"].append(new_log)
        return new_stock
    else:
        try:
            supabase = get_supabase_client()
            
            # 1. Mengambil info stok produk terkini
            prod_res = supabase.table("products").select("product_name, stock").eq("id", product_id).execute()
            if not prod_res.data:
                raise ValueError("Produk tidak ditemukan di database.")
                
            prod = prod_res.data[0]
            current_stock = float(prod["stock"])
            new_stock = current_stock + quantity
            
            # 2. Update quantity/stock pada tabel products
            update_res = supabase.table("products").update({"stock": new_stock}).eq("id", product_id).execute()
            if not update_res.data:
                raise RuntimeError("Gagal memperbarui stok produk di database.")
                
            note_clean = note.strip() if (note and isinstance(note, str) and note.strip()) else "Penambahan stok masuk"
            # 3. Insert transaksi ke tabel stock_log
            log_data = {
                "product_id": product_id,
                "user_id": user_id,
                "activity": "INBOUND",
                "quantity": quantity,
                "note": note_clean
            }
            if date_str:
                try:
                    dt = datetime.datetime.strptime(date_str, "%Y-%m-%d %H:%M:%S")
                    log_data["created_at"] = dt.isoformat()
                except ValueError:
                    log_data["created_at"] = date_str
            
            log_res = supabase.table("stock_log").insert(log_data).execute()
            if not log_res.data:
                raise RuntimeError("Gagal mencatat log transaksi masuk di database.")
                
            return new_stock
        except Exception as e:
            if isinstance(e, (ValueError, RuntimeError)):
                raise e
            raise RuntimeError(f"Database error saat menambah stok: {str(e)}")

def reduce_stock(product_id: str, quantity: float, note: str = "", user_id: str = None, date_str: str = None) -> float:
    """
    Mengurangi stok produk dari database (Outbound untuk kebutuhan operasional).
    Catatan / keterangan bersifat opsional (default: 'Kebutuhan operasional').
    Mencatat riwayat transaksi ke tabel stock_log.
    """
    if quantity <= 0:
        raise ValueError("Jumlah pemotongan stok harus lebih besar dari 0.")
    note_clean = note.strip() if (note and isinstance(note, str) and note.strip()) else "Kebutuhan operasional"

    is_demo = st.session_state.get("is_demo", True)
    
    if is_demo:
        products = st.session_state.get("products", [])
        prod = next((p for p in products if p["id"] == product_id), None)
        if not prod:
            raise ValueError("Produk tidak ditemukan di database.")
            
        if prod["stock"] < quantity:
            raise ValueError(f"Stok tidak mencukupi! Stok saat ini untuk {prod['product_name']} adalah {prod['stock']} {prod['unit']}.")
            
        prod["stock"] -= quantity
        new_stock = prod["stock"]
        
        # Format tanggal transaksi
        created_at_str = date_str if date_str else datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        
        # Tambah ke log
        new_log = {
            "id": str(uuid.uuid4()),
            "created_at": created_at_str,
            "product_id": product_id,
            "product_name": prod["product_name"],
            "unit": prod.get("unit", ""),
            "activity": "OUTBOUND",
            "quantity": quantity,
            "admin": st.session_state.get("full_name", "Admin"),
            "note": note_clean
        }
        st.session_state["stock_logs"].append(new_log)
        return new_stock
    else:
        try:
            supabase = get_supabase_client()
            
            # 1. Mengambil info stok produk terkini
            prod_res = supabase.table("products").select("product_name, stock, unit").eq("id", product_id).execute()
            if not prod_res.data:
                raise ValueError("Produk tidak ditemukan di database.")
                
            prod = prod_res.data[0]
            current_stock = float(prod["stock"])
            
            if current_stock < quantity:
                raise ValueError(f"Stok tidak mencukupi! Stok saat ini untuk {prod['product_name']} adalah {current_stock} {prod['unit']}.")
                
            new_stock = current_stock - quantity
            
            # 2. Update quantity/stock pada tabel products
            update_res = supabase.table("products").update({"stock": new_stock}).eq("id", product_id).execute()
            if not update_res.data:
                raise RuntimeError("Gagal memperbarui stok produk di database.")
                
            # 3. Insert transaksi ke tabel stock_log
            log_data = {
                "product_id": product_id,
                "user_id": user_id,
                "activity": "OUTBOUND",
                "quantity": quantity,
                "note": note_clean
            }
            if date_str:
                try:
                    dt = datetime.datetime.strptime(date_str, "%Y-%m-%d %H:%M:%S")
                    log_data["created_at"] = dt.isoformat()
                except ValueError:
                    log_data["created_at"] = date_str
            
            log_res = supabase.table("stock_log").insert(log_data).execute()
            if not log_res.data:
                raise RuntimeError("Gagal mencatat log transaksi keluar di database.")
                
            return new_stock
        except Exception as e:
            if isinstance(e, (ValueError, RuntimeError)):
                raise e
            raise RuntimeError(f"Database error saat memotong stok: {str(e)}")

def get_stock_logs() -> list:
    """
    Mengambil riwayat log stok secara real-time dari Supabase atau session state.
    """
    is_demo = st.session_state.get("is_demo", True)
    if is_demo:
        return st.session_state.get("stock_logs", [])
    else:
        from services.db_service import fetch_stock_logs
        return fetch_stock_logs()

def update_stock(product_id: str, new_stock: float) -> float:
    """
    Memperbarui stok produk secara langsung tanpa mencatat log transaksi (misal: koreksi stok manual).
    """
    if new_stock < 0:
        raise ValueError("Stok tidak boleh bernilai negatif.")
        
    is_demo = st.session_state.get("is_demo", True)
    if is_demo:
        products = st.session_state.get("products", [])
        prod = next((p for p in products if p["id"] == product_id), None)
        if not prod:
            raise ValueError("Produk tidak ditemukan di database.")
        prod["stock"] = new_stock
        return new_stock
    else:
        try:
            supabase = get_supabase_client()
            update_res = supabase.table("products").update({"stock": new_stock}).eq("id", product_id).execute()
            if not update_res.data:
                raise RuntimeError("Gagal memperbarui stok produk di database.")
            return new_stock
        except Exception as e:
            if isinstance(e, (ValueError, RuntimeError)):
                raise e
            raise RuntimeError(f"Database error saat memperbarui stok produk: {str(e)}")

def validate_stock(product_id: str, quantity_to_reduce: float) -> bool:
    """
    Validasi apakah stok produk cukup untuk dikurangi sebesar quantity_to_reduce.
    Mengembalikan True jika stok cukup, False jika tidak.
    """
    if quantity_to_reduce <= 0:
        return False
        
    is_demo = st.session_state.get("is_demo", True)
    if is_demo:
        products = st.session_state.get("products", [])
        prod = next((p for p in products if p["id"] == product_id), None)
        if not prod:
            return False
        return prod["stock"] >= quantity_to_reduce
    else:
        try:
            supabase = get_supabase_client()
            prod_res = supabase.table("products").select("stock").eq("id", product_id).execute()
            if not prod_res.data:
                return False
            current_stock = float(prod_res.data[0]["stock"])
            return current_stock >= quantity_to_reduce
        except Exception:
            return False

def record_waste(product_id: str, quantity: float, reason: str, user_id: str = None, date_str: str = None) -> float:
    """
    Mencatat transaksi bahan baku rusak / terbuang (Waste).
    Otomatis mengurangi stok produk, mencatat ke waste log & audit trail stock_log.
    Mendukung mode database Supabase maupun Mode Demo.
    """
    if quantity <= 0:
        raise ValueError("Kuantitas waste harus lebih besar dari 0.")
    if not reason or not isinstance(reason, str) or not reason.strip():
        raise ValueError("Alasan bahan baku rusak / terbuang wajib diisi.")
        
    is_demo = st.session_state.get("is_demo", True)
    
    if is_demo:
        products = st.session_state.get("products", [])
        prod = next((p for p in products if p["id"] == product_id), None)
        if not prod:
            raise ValueError("Produk tidak ditemukan.")
            
        if prod["stock"] < quantity:
            raise ValueError(f"Kuantitas waste melebihi stok! Stok saat ini untuk {prod['product_name']} adalah {prod['stock']} {prod['unit']}.")
            
        prod["stock"] -= quantity
        new_stock = prod["stock"]
        
        created_at_str = date_str if date_str else datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        admin_name = st.session_state.get("full_name", "Admin")
        
        new_stock_log = {
            "id": str(uuid.uuid4()),
            "created_at": created_at_str,
            "product_id": product_id,
            "product_name": prod["product_name"],
            "unit": prod.get("unit", ""),
            "activity": "WASTE",
            "quantity": quantity,
            "admin": admin_name,
            "note": reason.strip()
        }
        st.session_state["stock_logs"].append(new_stock_log)
        
        new_waste_log = {
            "id": str(uuid.uuid4()),
            "created_at": created_at_str,
            "product_id": product_id,
            "product_name": prod["product_name"],
            "unit": prod.get("unit", ""),
            "quantity": quantity,
            "reason": reason.strip(),
            "admin": admin_name
        }
        st.session_state["waste"].append(new_waste_log)
        return new_stock
    else:
        from services.db_service import record_waste_db
        if not user_id:
            user_id = st.session_state.get("user_id")
        return record_waste_db(product_id=product_id, user_id=user_id, quantity=quantity, reason=reason, date_str=date_str)

def record_production(ingredient_cuts: list, finished_additions: list, user_id: str = None) -> None:
    """
    Mencatat transaksi hasil kalkulasi produksi secara atomik:
    1. Memotong stok bahan baku (OUTBOUND log)
    2. Menambah stok produk sate jadi (INBOUND log)
    """
    is_demo = st.session_state.get("is_demo", True)
    now_str = datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    admin_name = st.session_state.get("full_name", "Admin")
    
    if is_demo:
        products = st.session_state.get("products", [])
        # Potong stok bahan baku
        for item in ingredient_cuts:
            prod = next((p for p in products if p["id"] == item["product_id"]), None)
            if prod:
                prod["stock"] -= item["quantity"]
                st.session_state["stock_logs"].append({
                    "id": str(uuid.uuid4()),
                    "created_at": now_str,
                    "product_id": prod["id"],
                    "product_name": prod["product_name"],
                    "activity": "OUTBOUND",
                    "quantity": item["quantity"],
                    "admin": admin_name,
                    "note": f"Potong stok bahan baku untuk produksi sate"
                })
        # Tambah stok produk jadi
        for item in finished_additions:
            prod = next((p for p in products if p["product_name"] == item["product_name"]), None)
            if prod:
                prod["stock"] += item["quantity"]
                st.session_state["stock_logs"].append({
                    "id": str(uuid.uuid4()),
                    "created_at": now_str,
                    "product_id": prod["id"],
                    "product_name": prod["product_name"],
                    "activity": "INBOUND",
                    "quantity": item["quantity"],
                    "admin": admin_name,
                    "note": f"Hasil produksi sate sebanyak {item['porsi']} porsi"
                })
            else:
                new_id = str(uuid.uuid4())
                new_prod = {
                    "id": new_id,
                    "product_name": item["product_name"],
                    "category": "Produk Jadi",
                    "stock": item["quantity"],
                    "unit": "tusuk",
                    "minimum_stock": 50.0,
                    "image_url": None
                }
                st.session_state["products"].append(new_prod)
                st.session_state["stock_logs"].append({
                    "id": str(uuid.uuid4()),
                    "created_at": now_str,
                    "product_id": new_id,
                    "product_name": item["product_name"],
                    "activity": "INBOUND",
                    "quantity": item["quantity"],
                    "admin": admin_name,
                    "note": f"Hasil produksi sate baru sebanyak {item['porsi']} porsi"
                })
    else:
        supabase = get_supabase_client()
        if not user_id:
            user_id = st.session_state.get("user_id")
            
        for item in ingredient_cuts:
            # Fetch current stock
            res = supabase.table("products").select("stock").eq("id", item["product_id"]).execute()
            if res.data:
                curr = float(res.data[0]["stock"])
                new_stk = max(0.0, curr - item["quantity"])
                supabase.table("products").update({"stock": new_stk}).eq("id", item["product_id"]).execute()
                supabase.table("stock_log").insert({
                    "product_id": item["product_id"],
                    "user_id": user_id,
                    "activity": "OUTBOUND",
                    "quantity": item["quantity"],
                    "note": "Potong stok bahan baku untuk produksi sate"
                }).execute()

        for item in finished_additions:
            res = supabase.table("products").select("id, stock").eq("product_name", item["product_name"]).execute()
            if res.data:
                prod_id = res.data[0]["id"]
                curr = float(res.data[0]["stock"])
                new_stk = curr + item["quantity"]
                supabase.table("products").update({"stock": new_stk}).eq("id", prod_id).execute()
                supabase.table("stock_log").insert({
                    "product_id": prod_id,
                    "user_id": user_id,
                    "activity": "INBOUND",
                    "quantity": item["quantity"],
                    "note": f"Hasil produksi sate sebanyak {item['porsi']} porsi"
                }).execute()
            else:
                ins = supabase.table("products").insert({
                    "product_name": item["product_name"],
                    "category": "Produk Jadi",
                    "stock": item["quantity"],
                    "unit": "tusuk",
                    "minimum_stock": 50.0
                }).execute()
                if ins.data:
                    prod_id = ins.data[0]["id"]
                    supabase.table("stock_log").insert({
                        "product_id": prod_id,
                        "user_id": user_id,
                        "activity": "INBOUND",
                        "quantity": item["quantity"],
                        "note": f"Hasil produksi sate baru sebanyak {item['porsi']} porsi"
                    }).execute()

