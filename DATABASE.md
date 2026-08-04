# 🗄️ DATABASE DOCUMENTATION - WEB SATE TAICHAN KALCER

Dokumentasi terperinci mengenai struktur tabel, tipe data, indeks, relasi Foreign Key, dan constraint RDBMS PostgreSQL (Supabase).

---

## 📐 ERD Diagram & Skema Relasi

```mermaid
erDiagram
    users ||--o{ stock_log : "mencatat"
    users ||--o{ waste : "mencatat"
    products ||--o{ stock_log : "memiliki riwayat"
    products ||--o{ waste : "memiliki riwayat waste"
    products ||--o{ recipes : "bahan baku resep"

    users {
        uuid id PK
        varchar username UK
        varchar password_hash
        varchar full_name
        timestamptz created_at
        timestamptz updated_at
    }

    products {
        uuid id PK
        varchar product_name UK
        varchar category
        numeric stock
        varchar unit
        numeric minimum_stock
        text image_url
        timestamptz created_at
        timestamptz updated_at
    }

    recipes {
        uuid id PK
        varchar menu_name
        uuid ingredient_id FK
        numeric quantity
        varchar unit
        timestamptz created_at
        timestamptz updated_at
    }

    stock_log {
        uuid id PK
        uuid product_id FK
        uuid user_id FK
        varchar activity
        numeric quantity
        text note
        timestamptz created_at
    }

    waste {
        uuid id PK
        uuid product_id FK
        uuid user_id FK
        numeric quantity
        text reason
        timestamptz created_at
    }
```

---

## 📋 RINCIAN TABEL DATABASE

### 1. Tabel `users`
- **Fungsi**: Menyimpan data autentikasi admin/pengguna sistem.
- **Primary Key**: `id` (UUID)
- **Foreign Key**: Tidak ada.
- **Struktur Field**:

| Field Name | Data Type | Constraint | Deskripsi |
| :--- | :--- | :--- | :--- |
| `id` | `UUID` | `PRIMARY KEY, DEFAULT gen_random_uuid()` | ID unik pengguna |
| `username` | `VARCHAR(50)` | `NOT NULL, UNIQUE` | Username untuk login |
| `password_hash` | `VARCHAR(255)` | `NOT NULL` | Password ter-hash Bcrypt |
| `full_name` | `VARCHAR(100)` | `NOT NULL` | Nama lengkap pengguna/admin |
| `created_at` | `TIMESTAMPTZ` | `NOT NULL, DEFAULT NOW()` | Waktu registrasi |
| `updated_at` | `TIMESTAMPTZ` | `NOT NULL, DEFAULT NOW()` | Waktu pembaruan akun |

---

### 2. Tabel `products`
- **Fungsi**: Menyimpan data inventaris (bahan baku, bumbu, pelengkap, produk sate jadi).
- **Primary Key**: `id` (UUID)
- **Foreign Key**: Tidak ada.
- **Struktur Field**:

| Field Name | Data Type | Constraint | Deskripsi |
| :--- | :--- | :--- | :--- |
| `id` | `UUID` | `PRIMARY KEY, DEFAULT gen_random_uuid()` | ID unik produk |
| `product_name` | `VARCHAR(150)` | `NOT NULL, UNIQUE` | Nama produk/bahan baku |
| `category` | `VARCHAR(50)` | `NOT NULL` | Kategori (Bahan Baku/Produk Jadi/Bumbu/Pelengkap) |
| `stock` | `NUMERIC(10,2)` | `NOT NULL, DEFAULT 0.00, CHECK (stock >= 0)` | Kuantitas stok saat ini |
| `unit` | `VARCHAR(20)` | `NOT NULL` | Satuan (kg, L, pcs, tusuk) |
| `minimum_stock` | `NUMERIC(10,2)` | `NOT NULL, DEFAULT 0.00, CHECK (minimum_stock >= 0)` | Batas aman minimum stok |
| `image_url` | `TEXT` | `NULL` | Public URL / Data URI foto produk |
| `created_at` | `TIMESTAMPTZ` | `NOT NULL, DEFAULT NOW()` | Waktu pembuatan |
| `updated_at` | `TIMESTAMPTZ` | `NOT NULL, DEFAULT NOW()` | Waktu pembaruan terakhir |

---

### 3. Tabel `recipes` (Bill of Materials)
- **Fungsi**: Formulasi resep yang menghubungkan menu sate dengan kebutuhan bahan baku per porsi (10 tusuk).
- **Primary Key**: `id` (UUID)
- **Foreign Key**: `ingredient_id` -> `products(id)` ON DELETE CASCADE.
- **Struktur Field**:

| Field Name | Data Type | Constraint | Deskripsi |
| :--- | :--- | :--- | :--- |
| `id` | `UUID` | `PRIMARY KEY, DEFAULT gen_random_uuid()` | ID unik resep |
| `menu_name` | `VARCHAR(150)` | `NOT NULL` | Nama menu sate jadi |
| `ingredient_id` | `UUID` | `NOT NULL, REFERENCES products(id) ON DELETE CASCADE` | ID produk bahan baku |
| `quantity` | `NUMERIC(10,4)` | `NOT NULL, CHECK (quantity > 0)` | Jumlah kebutuhan per 1 porsi |
| `unit` | `VARCHAR(20)` | `NOT NULL` | Satuan bahan baku |
| `created_at` | `TIMESTAMPTZ` | `NOT NULL, DEFAULT NOW()` | Waktu pembuatan |
| `updated_at` | `TIMESTAMPTZ` | `NOT NULL, DEFAULT NOW()` | Waktu pembaruan |

---

### 4. Tabel `stock_log` (Audit Trail)
- **Fungsi**: Pencatatan audit trail seluruh pergerakan stok gudang.
- **Primary Key**: `id` (UUID)
- **Foreign Keys**: 
  - `product_id` -> `products(id)` ON DELETE CASCADE
  - `user_id` -> `users(id)` ON DELETE RESTRICT
- **Struktur Field**:

| Field Name | Data Type | Constraint | Deskripsi |
| :--- | :--- | :--- | :--- |
| `id` | `UUID` | `PRIMARY KEY, DEFAULT gen_random_uuid()` | ID unik log |
| `product_id` | `UUID` | `NOT NULL, REFERENCES products(id) ON DELETE CASCADE` | ID produk terikat |
| `user_id` | `UUID` | `NOT NULL, REFERENCES users(id) ON DELETE RESTRICT` | ID admin penanggung jawab |
| `activity` | `VARCHAR(50)` | `NOT NULL, CHECK (activity IN ('INBOUND','OUTBOUND','WASTE'))` | Jenis transaksi stok |
| `quantity` | `NUMERIC(10,2)` | `NOT NULL, CHECK (quantity > 0)` | Jumlah pergerakan stok |
| `note` | `TEXT` | `NULL` | Catatan transaksi |
| `created_at` | `TIMESTAMPTZ` | `NOT NULL, DEFAULT NOW()` | Waktu transaksi terjadi |

---

### 5. Tabel `waste`
- **Fungsi**: Pencatatan khusus bahan baku rusak/kedaluwarsa yang terbuang.
- **Primary Key**: `id` (UUID)
- **Foreign Keys**: 
  - `product_id` -> `products(id)` ON DELETE CASCADE
  - `user_id` -> `users(id)` ON DELETE RESTRICT
- **Struktur Field**:

| Field Name | Data Type | Constraint | Deskripsi |
| :--- | :--- | :--- | :--- |
| `id` | `UUID` | `PRIMARY KEY, DEFAULT gen_random_uuid()` | ID unik waste log |
| `product_id` | `UUID` | `NOT NULL, REFERENCES products(id) ON DELETE CASCADE` | ID bahan baku terbuang |
| `user_id` | `UUID` | `NOT NULL, REFERENCES users(id) ON DELETE RESTRICT` | ID admin pelapor |
| `quantity` | `NUMERIC(10,2)` | `NOT NULL, CHECK (quantity > 0)` | Kuantitas terbuang |
| `reason` | `TEXT` | `NOT NULL` | Alasan kerusakan/terbuang |
| `created_at` | `TIMESTAMPTZ` | `NOT NULL, DEFAULT NOW()` | Waktu insiden dicatat |
