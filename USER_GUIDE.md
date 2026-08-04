# 📖 USER GUIDE - PANDUAN PENGGUNA AWAM

Panduan penggunaan langkah-demi-langkah aplikasi Web Inventory & Management System **Sate Taichan Kalcer** yang dirancang untuk pengguna awam/operasional outlet.

---

## 🔑 1. Cara Login ke Sistem

1. Buka browser Anda dan akses URL aplikasi.
2. Masukkan **Username** dan **Password** admin Anda.
3. Klik tombol **"Masuk ke Sistem"**.
4. *(Opsional)* Jika belum terhubung ke database cloud, klik tombol **"Masuk dengan Mode Demo (Bypass)"** di bagian bawah form.

---

## 📊 2. Menggunakan Dashboard

- **Ringkasan Metrik**: Lihat Total Jenis Produk, Total Stok Keseluruhan, Barang Stok Menipis, dan Aktivitas Hari Ini.
- **Peringatan Stok Menipis**: Perhatikan kotak peringatan berwarna merah jika ada bahan baku yang berada di bawah stok aman minimum.
- **Grafik Interaktif**: Amati grafik tren perubahan stok masuk/keluar dan grafik bahan terbuang.
- **Feed Aktivitas**: Lihat riwayat aktivitas transaksi terkini.

---

## 📦 3. Manajemen Kelola Produk

1. Pilih menu **Kelola Produk** pada sidebar navigasi.
2. **Tambah Produk Baru**:
   - Klik tombol **`➕ Tambah Produk`**.
   - Isi Nama Produk, Kategori, Stok Awal, Satuan (kg, L, pcs, tusuk), dan Batas Stok Minimal.
   - Unggah foto produk (opsional).
   - Klik **"Simpan Produk"**.
3. **Edit Produk**:
   - Klik tombol **`✏️ Edit Produk`**.
   - Pilih nama produk yang ingin diubah detailnya.
   - Ubah data atau ganti foto produk, lalu klik **"Simpan Perubahan"**.
4. **Hapus Produk**:
   - Klik tombol **`🗑️ Hapus Produk`**, pilih nama produk, dan konfirmasi hapus.

---

## 📥 4. Menambah Stok Bahan (Inbound)

1. Pilih menu **Tambah Bahan**.
2. Pilih nama bahan baku yang baru datang/dibeli dari supplier.
3. Masukkan **Jumlah Tambah Stok** dan pilih **Tanggal Transaksi**.
4. Isi catatan tambahan (misal: "Pengadaan pasar pagi").
5. Klik **"Simpan Transaksi Masuk"**. Stok akan otomatis bertambah.

---

## 📤 5. Memotong Stok Bahan (Outbound)

1. Pilih menu **Potong Stok**.
2. Pilih bahan baku yang diambil dari gudang untuk keperluan dapur.
3. Masukkan **Jumlah Potong Stok** dan pilih **Tanggal Transaksi**.
4. Isi **Catatan / Keperluan** (wajib diisi, misal: "Produksi 100 porsi").
5. Klik **"Simpan Transaksi Keluar"**. Sistem akan memastikan stok tidak bernilai negatif.

---

## 🗑️ 6. Mencatat Bahan Terbuang (Waste Tracker)

1. Pilih menu **Waste Tracker**.
2. Pilih bahan baku yang rusak, kedaluwarsa, atau busuk.
3. Masukkan kuantitas bahan yang terbuang.
4. Tuliskan **Alasan Rusak / Terbuang** (misal: "Cabai busuk karena lembab").
5. Klik **"Simpan Data Waste"**. Stok akan otomatis terpotong dan tercatat di riwayat waste.

---

## 🎯 7. Kalkulator Produksi (Estimasi Resep)

1. Pilih menu **Kalkulator Produksi**.
2. Masukkan target porsi sate yang ingin dibuat (misal: `10 Porsi`).
3. Lihat tabel **Hasil Analisis Kebutuhan Bahan**:
   - Jika stok di gudang **kurang**, alert merah akan tampil dan produksi ditahan.
   - Jika seluruh stok **cukup**, alert hijau tampil.
4. Klik tombol **"Konfirmasi Produksi & Potong Stok Gudang"**:
   - Stok bahan baku otomatis terpotong.
   - Stok produk sate jadi otomatis bertambah.

---

## 📑 8. Meninjau Stock Log & Ekspor CSV

1. Pilih menu **Stock Log**.
2. Gunakan filter tanggal, jenis transaksi (INBOUND/OUTBOUND/WASTE), atau pilih nama produk.
3. Gunakan kotak pencarian kata kunci untuk mencari transaksi tertentu.
4. Klik tombol **`📥 Ekspor Data ke CSV`** untuk mengunduh laporan ke file Excel/CSV.

---

## 🚪 9. Logout dari Aplikasi

- Klik menu **Logout** di bagian bawah sidebar untuk keluar secara aman dari sistem.
