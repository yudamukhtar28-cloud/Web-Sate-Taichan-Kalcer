# 🚀 DEPLOYMENT GUIDE & PRODUCTION CHECKLIST

Panduan penyebaran (*deployment*) dan instalasi produksi aplikasi Web Sate Taichan Kalcer pada **Streamlit Community Cloud** maupun Server Lokal / VPS Linux.

---

## 📋 PRE-DEPLOYMENT CHECKLIST

Sebelum melakukan deployment ke lingkungan produksi, pastikan:

- [x] Kode terbebas dari *hardcoded API keys*, password, atau URL database rahasia.
- [x] Berkats `.env` telah didaftarkan pada `.gitignore` agar tidak terunggah ke repositori publik.
- [x] Seluruh pustaka terdaftar secara presisi pada `requirements.txt`.
- [x] Skema database [database/schema.sql](database/schema.sql) telah dieksekusi di SQL Editor Supabase.
- [x] Storage bucket `product-images` di Supabase Storage telah dibuat dengan akses *Public Read*.

---

## 🌐 OPSI 1: DEPLOYMENT KE STREAMLIT COMMUNITY CLOUD (RECOMMENDED)

### Langkah 1: Push Kode ke GitHub
1. Pastikan repositori GitHub Anda bersifat **Public** atau **Private**.
2. Push seluruh perubahan versi rilis terbaru ke branch `main`.

### Langkah 2: Hubungkan ke Streamlit Cloud
1. Akses portal [share.streamlit.io](https://share.streamlit.io) dan login menggunakan akun GitHub Anda.
2. Klik tombol **"New app"**.
3. Pilih repositori `web-sate-taichan`, branch `main`, dan set Main file path menjadi `app.py`.

### Langkah 3: Konfigurasi Streamlit Secrets
1. Pada halaman pengaturan deployment Streamlit Cloud, buka bagian **Advanced settings -> Secrets**.
2. Masukkan variabel environment Supabase Anda dalam format TOML:

```toml
SUPABASE_URL = "https://your-project-id.supabase.co"
SUPABASE_KEY = "your-supabase-anon-key"
```

3. Klik **Save** dan **Deploy!**. Aplikasi Anda akan aktif secara publik dalam beberapa detik.

---

## 🖥️ OPSI 2: DEPLOYMENT DI LINGKUNGAN LOKAL / VPS LINUX

### Langkah 1: Instalasi Python & Git
```bash
sudo apt update && sudo apt install -y python3 python3-pip python3-venv git
```

### Langkah 2: Clone Repositori & Buat Virtual Environment
```bash
git clone https://github.com/username/web-sate-taichan.git
cd web-sate-taichan

python3 -m venv .venv
source .venv/bin/activate
```

### Langkah 3: Install Dependensi
```bash
pip install --upgrade pip
pip install -r requirements.txt
```

### Langkah 4: Buat File `.env`
```bash
cp .env.example .env
nano .env
```
Isikan nilai `SUPABASE_URL` dan `SUPABASE_KEY` sesuai kredensial Supabase Anda.

### Langkah 5: Jalankan Streamlit Service dalam Background (systemd / nohup)
```bash
nohup streamlit run app.py --server.port 8501 --server.address 0.0.0.0 &
```

---

## 🗄️ KONEKSI & KONFIGURASI SUPABASE CLOUD

### 1. Eksekusi Skema SQL Database
Buka portal Supabase ([supabase.com](https://supabase.com)) -> Buka menu **SQL Editor** -> Salin dan jalankan seluruh query dari `database/schema.sql`.

### 2. Konfigurasi Bucket Storage Gambar
1. Buka menu **Storage** pada dashboard Supabase.
2. Klik **"Create a new bucket"**.
3. Beri nama bucket: `product-images`.
4. Aktifkan opsi **"Public bucket"** (Public read access) agar URL foto produk dapat diakses dari aplikasi Web.

---

## 🔧 TROUBLESHOOTING UMUM

1. **Error: Supabase Credentials Not Found**:
   - *Penyebab*: Berkas `.env` belum dibuat di lokal atau Secrets belum diisi di Streamlit Cloud.
   - *Solusi*: Pastikan nama kunci variabel adalah `SUPABASE_URL` dan `SUPABASE_KEY`.

2. **Gambar Upload Tidak Tampil**:
   - *Penyebab*: Storage bucket `product-images` belum dibuat atau belum bersifat Public.
   - *Solusi*: Buat bucket `product-images` di Supabase Storage dan set statusnya menjadi Public.

3. **Session State Expired Terlalu Cepat**:
   - *Penyebab*: `SESSION_TIMEOUT` diatur terlalu singkat.
   - *Solusi*: Sesuaikan nilai `SESSION_TIMEOUT` pada `services/auth_service.py` (Default: 1800 detik / 30 menit).
