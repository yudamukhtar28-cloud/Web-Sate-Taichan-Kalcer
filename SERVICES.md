# ⚙️ SERVICES DOCUMENTATION - API & BUSINESS LOGIC LAYER

Dokumentasi lengkap seluruh modul Service Layer yang mengisolasi Business Logic, autentikasi, dan kueri database pada aplikasi Web Sate Taichan Kalcer.

---

## 📚 DAFTAR SERVICE

### 1. `auth_service.py`
Mengelola autentikasi admin, hashing password, dan pemantauan sesi idle timeout.

#### Functions / Methods:

- **`hash_password(password: str) -> str`**:
  - *Fungsi*: Meng-hash password plaintext menggunakan algoritma Bcrypt.
  - *Param*: `password` (str)
  - *Return*: String hashed password.

- **`verify_password(password: str, hashed_password: str) -> bool`**:
  - *Fungsi*: Memverifikasi kesesuaian password plaintext dengan hash.
  - *Param*: `password` (str), `hashed_password` (str)
  - *Return*: `True` jika cocok, `False` jika salah.

- **`login(username: str, password: str) -> dict`**:
  - *Fungsi*: Melakukan proses autentikasi admin ke Supabase `users`.
  - *Param*: `username` (str), `password` (str)
  - *Return*: `{"success": bool, "message": str}`

- **`logout() -> None`**:
  - *Fungsi*: Menghapus status login dan mengosongkan session state.

- **`check_session() -> bool`**:
  - *Fungsi*: Memeriksa apakah sesi telah melebihi batas waktu idle 30 menit (`SESSION_TIMEOUT = 1800`).
  - *Return*: `True` jika valid, `False` jika expired.

---

### 2. `dashboard_service.py`
Mengagregasi data mentah dan kalkulasi statistik metrik ringkasan eksekutif.

#### Functions / Methods:

- **`get_dashboard_raw_data() -> tuple`**:
  - *Fungsi*: Mengambil tuple data mentah `(products, stock_logs, waste_logs)` secara transparan dari Supabase atau demo session state.
  - *Return*: `(list, list, list)`

- **`calculate_dashboard_metrics(products: list, stock_logs: list) -> dict`**:
  - *Fungsi*: Menghitung ringkasan statistik metrik.
  - *Return*: `{"total_products": int, "total_stock": float, "total_low_stock": int, "today_activities": int, "low_stock_items": list}`

---

### 3. `product_service.py`
Menangani manajemen CRUD produk dan unggah foto produk.

#### Functions / Methods:

- **`get_products_list() -> list`**:
  - *Fungsi*: Mengambil seluruh daftar produk terdaftar.
  - *Return*: List of product dictionaries.

- **`upload_product_image(uploaded_file) -> str`**:
  - *Fungsi*: Mengunggah berkas gambar ke Supabase Storage (bucket `product-images`) atau mengonversi ke Base64 Data URI jika offline/demo mode.
  - *Return*: Public URL string / Data URI string.

- **`create_product(product_name, category, stock, unit, minimum_stock, image_url=None)`**:
  - *Fungsi*: Membuat produk baru dan membuat log awal jika stok > 0.

- **`update_product(product_id, product_name, category, unit, minimum_stock, image_url=None)`**:
  - *Fungsi*: Memperbarui detail produk.

- **`delete_product(product_id: str, product_name: str)`**:
  - *Fungsi*: Menghapus produk secara permanen dari sistem.

---

### 4. `stock_service.py`
Menangani pergerakan transaksi stok (Inbound, Outbound, Waste, dan Produksi).

#### Functions / Methods:

- **`add_stock(product_id, quantity, note, user_id, date_str=None) -> float`**:
  - *Fungsi*: Menambah stok masuk (INBOUND) dan mencatat ke audit trail.

- **`reduce_stock(product_id, quantity, note, user_id, date_str=None) -> float`**:
  - *Fungsi*: Memotong stok keluar (OUTBOUND) dengan validasi ketersediaan stok.

- **`validate_stock(product_id, quantity_to_reduce) -> bool`**:
  - *Fungsi*: Mengecek apakah stok mencukupi untuk dipotong.

- **`record_waste(product_id, quantity, reason, user_id=None, date_str=None) -> float`**:
  - *Fungsi*: Mencatat transaksi bahan baku terbuang ke tabel `waste` & `stock_log`.

- **`record_production(ingredient_cuts: list, finished_additions: list, user_id=None) -> None`**:
  - *Fungsi*: Mengeksekusi transaksi hasil produksi sate secara atomik.

---

### 5. `recipe_service.py`
Menangani pemuatan resep (Bill of Materials) dan kalkulasi estimasi bahan.

#### Functions / Methods:

- **`get_recipes() -> dict`**:
  - *Fungsi*: Mengambil data formulasi resep dari Supabase (`fetch_recipes`) atau fallback demo recipes.
  - *Return*: Dictionary of recipes keyed by menu name.

- **`calculate_production_requirements(targets: dict, recipes: dict, products: list) -> tuple`**:
  - *Fungsi*: Menghitung total kebutuhan bahan baku berdasarkan target porsi dan membandingkannya dengan stok gudang.
  - *Return*: `(calculation_results: list, shortage_detected: bool, total_needed: dict)`

---

### 6. `db_service.py`
Layer perantara kueri langsung ke Supabase PostgreSQL Client.

#### Functions / Methods:

- **`fetch_products() -> list`**: Mengambil daftar produk dari tabel `products`.
- **`fetch_stock_logs() -> list`**: Mengambil log stok bergabung dengan relasi nama produk & admin.
- **`fetch_waste_logs() -> list`**: Mengambil log waste bergabung dengan relasi nama produk & admin.
- **`fetch_recipes() -> dict`**: Mengambil data resep bergabung dengan relasi nama produk.
- **`record_waste_db(...) -> float`**: Menulis transaksi waste ke database Supabase secara aman.
