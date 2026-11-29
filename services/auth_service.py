import time
import bcrypt
import streamlit as st
from database.connection import get_supabase_client

# Konfigurasi durasi session idle dalam detik (misal: 30 menit = 1800 detik)
SESSION_TIMEOUT = 1800

def hash_password(password: str) -> str:
    """
    Meng-hash password menggunakan bcrypt dengan auto-generated salt.
    """
    salt = bcrypt.gensalt()
    hashed = bcrypt.hashpw(password.encode('utf-8'), salt)
    return hashed.decode('utf-8')

def verify_password(password: str, hashed_password: str) -> bool:
    """
    Verifikasi kesesuaian password plaintext dengan hash.
    """
    try:
        return bcrypt.checkpw(password.encode('utf-8'), hashed_password.encode('utf-8'))
    except Exception:
        return False

def login(username: str, password: str) -> dict:
    """
    Melakukan proses autentikasi admin.
    Return dictionary berisi status sukses/gagal dan pesan response.
    """
    # 1. Validasi Input Kosong
    if not username.strip():
        return {"success": False, "message": "Username tidak boleh kosong."}
    if not password.strip():
        return {"success": False, "message": "Password tidak boleh kosong."}

    try:
        supabase = get_supabase_client()
        
        # 2. Query ke tabel users
        response = supabase.table("users").select("*").eq("username", username.strip()).execute()
        
        if not response.data:
            return {"success": False, "message": "Username atau password salah."}
        
        user_data = response.data[0]
        
        # 3. Verifikasi Password Hashed
        if not verify_password(password, user_data["password_hash"]):
            return {"success": False, "message": "Username atau password salah."}
        
        # 4. Inisialisasi Session State Streamlit
        st.session_state["logged_in"] = True
        st.session_state["user_id"] = user_data["id"]
        st.session_state["username"] = user_data["username"]
        st.session_state["full_name"] = user_data["full_name"]
        st.session_state["last_activity"] = time.time()
        st.session_state["login_time"] = time.strftime("%Y-%m-%d %H:%M:%S")
        st.session_state["is_demo"] = False
        st.session_state["session_expired"] = False
        
        return {"success": True, "message": f"Selamat datang, {user_data['full_name']}!"}
        
    except Exception as e:
        return {"success": False, "message": f"Terjadi kesalahan koneksi: {str(e)}"}

def logout() -> None:
    """
    Mengakhiri session admin dan menghapus state terkait.
    """
    from database.connection import check_supabase_connection
    st.session_state["logged_in"] = False
    st.session_state["user_id"] = None
    st.session_state["username"] = None
    st.session_state["full_name"] = None
    st.session_state["last_activity"] = None
    st.session_state["login_time"] = None
    st.session_state["is_demo"] = not check_supabase_connection()
    # Biarkan session_expired diatur secara manual oleh check_session jika kadaluarsa

def check_session() -> bool:
    """
    Memeriksa keaktifan session berdasarkan waktu aktivitas terakhir.
    Mengembalikan True jika session masih valid, False jika tidak.
    """
    if not st.session_state.get("logged_in", False):
        return False
        
    current_time = time.time()
    last_activity = st.session_state.get("last_activity", 0)
    
    # Periksa apakah melebihi timeout
    if current_time - last_activity > SESSION_TIMEOUT:
        logout()
        st.session_state["session_expired"] = True
        return False
        
    # Update waktu aktivitas terakhir (slide session window)
    st.session_state["last_activity"] = current_time
    return True
