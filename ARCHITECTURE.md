# 🏛️ ARCHITECTURE DOCUMENTATION - WEB SATE TAICHAN KALCER

Dokumentasi arsitektur perangkat lunak, pola perancangan (design patterns), alur data (*data flow*), dan mekanisme keamanan pada aplikasi Web Sate Taichan Kalcer.

---

## 🏗️ 3-Tier Layered Architecture

Aplikasi menggunakan arsitektur berlapis 3 Tingkat (*3-Tier Architecture*) yang memisahkan tampilan visual (UI), logika bisnis (Service Layer), dan manajemen penyimpanan data (Database Layer).

```mermaid
graph TD
    subgraph Layer 1: Presentation / UI Layer
        UI_App[app.py Navigasi Streamlit]
        UI_Pages[pages/*.py Halaman Fitur Streamlit]
        UI_Comp[components/*.py Styling & Widgets]
    end

    subgraph Layer 2: Business Logic / Service Layer
        S_Auth[auth_service.py Authentication & Session]
        S_Dash[dashboard_service.py Aggregation & Metrics]
        S_Prod[product_service.py Product CRUD & Storage]
        S_Stock[stock_service.py Stock Transaction Logic]
        S_Recipe[recipe_service.py BOM Recipe Calculations]
        S_DB[db_service.py Supabase DB Adapter]
    end

    subgraph Layer 3: Persistence / Database Layer
        DB_Postgres[(Supabase PostgreSQL Database)]
        DB_Storage[(Supabase Storage Bucket: product-images)]
        Session_State[(Streamlit Session State / Demo Mode)]
    end

    UI_Pages --> UI_Comp
    UI_App --> UI_Pages
    UI_Pages --> S_Auth
    UI_Pages --> S_Dash
    UI_Pages --> S_Prod
    UI_Pages --> S_Stock
    UI_Pages --> S_Recipe

    S_Dash --> S_DB
    S_Prod --> S_DB
    S_Stock --> S_DB
    S_Recipe --> S_DB

    S_Auth --> DB_Postgres
    S_DB --> DB_Postgres
    S_Prod --> DB_Storage
    S_Auth -. Fallback .-> Session_State
    S_DB -. Fallback .-> Session_State
```

---

## 🔒 Authentication & Security Flow

```mermaid
sequenceDiagram
    autonumber
    actor Admin as User / Admin
    participant Guard as utils/auth_guard.py
    participant Auth as services/auth_service.py
    participant DB as database (users table)
    participant Session as st.session_state

    Admin->>Guard: Akses Halaman (misal: pages/dashboard.py)
    Guard->>Auth: check_session()
    alt Session Idle Timeout (> 1800s)
        Auth-->>Session: Reset logged_in = False, session_expired = True
        Auth-->>Guard: Return False
        Guard-->>Admin: Redirect st.switch_page("pages/login.py")
    else Session Active & Logged In
        Auth-->>Session: Update last_activity = NOW()
        Auth-->>Guard: Return True
        Guard-->>Admin: Render Halaman Operasional
    end
```

---

## 🔄 Data Flow: Transaksi Produksi & Stock Deduction

```mermaid
sequenceDiagram
    autonumber
    actor User as Admin
    participant UI as pages/production_calculator.py
    participant RS as services/recipe_service.py
    participant SS as services/stock_service.py
    participant DB as services/db_service.py & Supabase

    User->>UI: Input Target Porsi Produksi
    UI->>RS: calculate_production_requirements(targets, recipes, products)
    RS-->>UI: Return calculation_results, shortage_detected
    alt Stok Gudang Cukup (shortage_detected == False)
        User->>UI: Klik "Konfirmasi Produksi & Potong Stok"
        UI->>SS: record_production(ingredient_cuts, finished_additions)
        SS->>DB: Deduct Raw Material Stock & Insert OUTBOUND Stock Log
        SS->>DB: Add Finished Product Stock & Insert INBOUND Stock Log
        SS-->>UI: Transaksi Sukses
        UI-->>User: Refresh & Tampilkan Notification Success
    else Stok Gudang Kurang (shortage_detected == True)
        UI-->>User: Disable Button & Tampilkan Alert Warning Defisit
    end
```

---

## 📁 Deskripsi Peran Modul

1. **`app.py`**: Berfungsi sebagai pengendali navigasi utama Streamlit (`st.navigation`). Menjamin navigasi dinamis sesuai status autentikasi.
2. **`components/`**: Komponen modular reusable (Metric Cards, Plotly Charts, Custom Headers, Sidebar Profile, Form Containers, Data Table wrappers, dan CSS injection).
3. **`services/`**: Seluruh *business logic* diletakkan pada folder ini untuk menjamin isolasi logika dan kemudahan pengujian (*unit testing* & *E2E testing*).
4. **`utils/auth_guard.py`**: Middleware pengaman halaman yang memverifikasi keaktifan sesi sebelum komponen halaman di-render.
5. **`database/`**: Berisi manajemen koneksi Supabase di-cache (`st.cache_resource`), skema SQL terstruktur, dan seeder admin.
