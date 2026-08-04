# 🍢 WEB SATE TAICHAN KALCER - System Management Inventory & Production

Aplikasi berbasis web modern untuk pengelolaan inventaris bahan baku, pemantauan barang terbuang (waste tracking), kalkulasi estimasi kebutuhan produksi sate, dan audit trail riwayat stok secara *real-time* berbasis Streamlit dan Supabase (PostgreSQL).

---

## 📌 Fitur Utama

- **🔐 System Authentication & Security**:
  - Hashing password aman menggunakan `bcrypt`.
  - Dukungan Autentikasi Supabase & Bypass Mode Demo.
  - Sesi otomatis timeout (idle timeout 30 menit) & Auth Guard halaman.
- **📊 Real-time Executive Dashboard**:
  - Ringkasan statistik (Total Produk, Total Stok, Stok Menipis, Aktivitas Hari Ini).
  - Alert banner otomatis jika terdapat bahan baku di bawah stok minimum.
  - Chart Plotly interaktif (Inbound vs Outbound line chart, Waste bar chart).
  - Feed aktivitas transaksi stok terbaru.
- **📦 Product & Inventory Management**:
  - CRUD produk/bahan baku (Tambah, Edit, Hapus, Lihat).
  - Unggah foto produk ke Supabase Storage dengan fallback Base64.
  - Preview thumbnail foto produk langsung di data tabel.
  - Filter kategori ("Bahan Baku", "Produk Jadi", "Bumbu", "Pelengkap") dan pencarian produk.
- **📥 Inbound & Outbound Stock Management**:
  - Pencatatan stok masuk (Inbound) & pemotongan stok keluar gudang (Outbound).
  - Validasi stok tidak boleh bernilai negatif atau melebihi stok yang ada.
  - Log otomatis ke tabel audit trail `stock_log`.
- **🗑️ Waste Tracker (Bahan Rusak/Terbuang)**:
  - Pencatatan bahan baku rusak/kedaluwarsa beserta alasan kerusakan.
  - Pemotongan stok otomatis dan sinkronisasi ke tabel `waste` & `stock_log`.
- **🎯 Dynamic Production Calculator (Bill of Materials)**:
  - Formulasi resep dinamis berbasis database (`recipes` table).
  - Kalkulasi otomatis kebutuhan bahan baku berdasarkan porsi target produksi.
  - Validasi stok gudang dengan tombol ketersediaan otomatis.
  - Eksekusi produksi atomik: potong bahan baku (Outbound) + tambah produk sate jadi (Inbound) + log transaksi.
- **📑 Stock Log & CSV Export**:
  - Audit trail seluruh riwayat stok lengkap dengan filter tanggal, jenis transaksi, produk, dan pencarian.
  - Fitur unduh/ekspor riwayat stok ke berkas `.csv`.

---

## 🛠️ Teknologi & Stack

- **Core**: Python 3.10+
- **Frontend / Framework**: Streamlit (v1.35.0+)
- **Database / Backend-as-a-Service**: Supabase (PostgreSQL RDBMS)
- **Object Storage**: Supabase Storage (`product-images` bucket)
- **Data Analytics & Visualization**: Pandas, Plotly Express
- **Security & Auth**: Bcrypt, Python-Dotenv

---

## 📂 Struktur Project

```text
WEB SATE TAICHAN/
│
├── app.py                      # Entry point navigasi aplikasi Streamlit
├── requirements.txt            # Daftar pustaka & dependensi Python
├── .env.example                # Template variabel lingkungan
├── README.md                   # Dokumentasi utama proyek
├── DATABASE.md                 # Dokumentasi struktur database
├── SERVICES.md                 # Dokumentasi service layer & API internal
├── USER_GUIDE.md               # Panduan penggunaan pengguna akhir
├── ARCHITECTURE.md             # Dokumentasi arsitektur sistem
├── DEPLOYMENT.md               # Panduan deployment & instalasi
│
├── components/                 # Komponen UI reusable Streamlit
│   ├── chart.py
│   ├── form.py
│   ├── header.py
│   ├── metric_card.py
│   ├── sidebar.py
│   ├── table.py
│   └── ui.py
│
├── config/                     # Konfigurasi aplikasi & data dummy
│   └── settings.py
│
├── database/                   # Skema SQL, koneksi & seeder
│   ├── connection.py
│   ├── schema.sql
│   └── seed.py
│
├── pages/                      # Halaman UI operasional (Streamlit v1.31+)
│   ├── add_stock.py
│   ├── dashboard.py
│   ├── login.py
│   ├── logout.py
│   ├── production_calculator.py
│   ├── products.py
│   ├── reduce_stock.py
│   ├── stock_log.py
│   └── waste.py
│
├── services/                   # Business Logic & Service Layer
│   ├── auth_service.py
│   ├── dashboard_service.py
│   ├── db_service.py
│   ├── product_service.py
│   ├── recipe_service.py
│   └── stock_service.py
│
└── utils/                      # Helper & Guard keamanan
    └── auth_guard.py
```

---

## 🚀 Cara Instalasi & Memulai

### 1. Clone & Buat Virtual Environment
```bash
git clone https://github.com/username/web-sate-taichan.git
cd web-sate-taichan

python -m venv .venv
# On Windows:
.venv\Scripts\activate
# On Linux/macOS:
source .venv/bin/activate
```

### 2. Install Dependensi
```bash
pip install -r requirements.txt
```

### 3. Konfigurasi Environment Variable (`.env`)
Salin file `.env.example` menjadi `.env`:
```bash
cp .env.example .env
```
Buka `.env` dan masukkan kredensial Supabase Anda:
```env
SUPABASE_URL=https://your-project-id.supabase.co
SUPABASE_KEY=your-supabase-anon-key
```

### 4. Eksekusi Database SQL
Jalankan isi dari [database/schema.sql](database/schema.sql) pada **SQL Editor Supabase** Anda untuk membuat tabel `users`, `products`, `stock_log`, `waste`, dan `recipes`.

### 5. Jalankan Aplikasi
```bash
streamlit run app.py
```

---

## 🔐 Akun Demo Bypass Default

Jika Supabase belum terhubung, Anda dapat masuk secara instan menggunakan Mode Demo:
- **Username**: `admin`
- **Password**: `admin`
- **Atau**: Klik tombol **"Masuk dengan Mode Demo (Bypass)"** pada halaman Login.

---

## 📜 Lisensi & Hak Cipta

Proyek ini dibuat dan dikembangkan untuk keperluan **Penulisan Ilmiah / Skripsi** (Sate Taichan Kalcer © 2026). Dilindungi di bawah lisensi MIT.
