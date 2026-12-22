# 🧾 Kasir UMKM Sederhana

Aplikasi kasir berbasis web untuk usaha kecil (warung kelontong, warung makan, kantin sekolah/kampus). Dibuat dengan **Python** dan **Streamlit** sebagai Proyek Akhir mata kuliah *Dasar-Dasar Pemrograman* (STT-NF).

Aplikasi ini membantu kasir mengelola katalog pangan, memasukkan pesanan ke keranjang, menghitung diskon otomatis, memproses pembayaran, dan mencetak struk, semuanya dari satu halaman.

---

## ✨ Fitur Utama

| Fitur | Keterangan |
|---|---|
| **Login & Daftar Akun** | Kasir masuk dengan username dan password. Akun baru bisa didaftarkan langsung dari halaman login. |
| **Katalog Produk** | Produk ditampilkan sebagai kartu, bisa difilter per jenis (*Harian* / *Jangka Panjang*) dan dicari berdasarkan nama atau kode. |
| **Keranjang Belanja** | Tambah produk dengan jumlah tertentu, ubah jumlah dengan tombol **+** / **−**, hapus item, atau kosongkan keranjang. |
| **Diskon Otomatis** | Diskon **10%** untuk total belanja minimal **Rp100.000**. Jika belum tercapai, aplikasi menampilkan kekurangan belanja untuk mendapat diskon. |
| **Produk Promo** | Produk tertentu punya potongan harga sendiri (contoh: Susu Segar diskon 15%). |
| **Pembayaran** | Hitung total, diskon, dan kembalian. Tersedia tombol nominal cepat (**Uang Pas**, Rp100.000, Rp200.000). |
| **Struk Belanja** | Struk ditampilkan setelah pembayaran dan bisa diunduh sebagai `.txt`. |
| **Pesan untuk Kasir** | Ringkasan pesanan di keranjang dalam bentuk teks siap dibacakan atau diteruskan ke kasir. |
| **Kelola Stok & Menu** | Tambah stok (+5) per produk dan tambah produk baru (kode, nama, jenis, harga, stok, diskon). Indikator stok 🟢 🟡 🔴. |
| **Ringkasan Omzet** | Header menampilkan jumlah barang di keranjang, total omzet, dan jumlah transaksi sesi berjalan. |

---

## 🚀 Cara Menjalankan

**Prasyarat:** Python 3.9 atau lebih baru.

```bash
# 1. (opsional) buat virtual environment
python -m venv venv
source venv/bin/activate        # Windows: venv\Scripts\activate

# 2. pasang dependensi
pip install -r requirements.txt

# 3. jalankan aplikasi
streamlit run app.py
```

Aplikasi akan terbuka otomatis di browser, `https://tugas-akhir-proyek-ddp-xtxnwhaevlwaatrrkpqy85.streamlit.app/`.

### Akun Demo

| Username | Password |
|---|---|
| `admin` | `admin123` |
| `kasir` | `kasir123` |

---

## 🗂️ Struktur Proyek

```
.
├── app.py             # Antarmuka Streamlit (tampilan, login, tab Kasir & Stok)
├── logika.py          # Logika bisnis murni (tanpa input/print)
├── requirements.txt   # Dependensi Python
└── README.md
```

Aplikasi sengaja dipisah menjadi dua lapisan:

- **`logika.py`**: berisi aturan kasir (produk, keranjang, diskon, struk, pembayaran). Tidak bergantung pada Streamlit sehingga mudah diuji dan dipakai ulang.
- **`app.py`**: hanya mengurus tampilan dan interaksi pengguna, lalu memanggil fungsi dari `logika.py`.

---

## 🧠 Isi `logika.py`

### Konstanta

| Nama | Nilai | Fungsi |
|---|---|---|
| `DISKON_PERSEN` | `10` | Persentase diskon belanja |
| `BATAS_DISKON` | `100_000` | Batas minimal total untuk mendapat diskon |
| `JENIS_PRODUK` | `("Harian", "Jangka Panjang")` | Daftar jenis produk (tuple, datanya tetap) |

### Class

| Class | Peran |
|---|---|
| `Produk` | Data satu produk (`kode`, `nama`, `jenis`, `harga`, `stok`). Method: `harga_akhir()`, `kategori_harga()` (Murah < Rp10.000, Sedang ≤ Rp30.000, Mahal di atasnya), `kurangi_stok()`. |
| `ProdukDiskon(Produk)` | Turunan `Produk` (**inheritance**) dengan atribut `potongan` (%). Meng-*override* `harga_akhir()` agar harga sudah terpotong. |
| `Keranjang` | Daftar pesanan satu pelanggan. Method: `cari()`, `tambah()` (memvalidasi jumlah dan stok), `hapus()`, `jumlah_barang()`. |

### Fungsi

| Fungsi | Keterangan |
|---|---|
| `buat_menu()` | Membuat data awal menu dalam dictionary `{kode: Produk}` (6 produk contoh). |
| `kelompokkan_produk(menu)` | Mengelompokkan produk berdasarkan jenis: `{jenis: [Produk, ...]}`. |
| `hitung_total(isi, indeks=0)` | Menghitung total keranjang secara **rekursif**. |
| `hitung_diskon(total)` | Mengembalikan diskon 10% jika total ≥ Rp100.000, selain itu 0. |
| `pesan_ke_kasir(keranjang)` | Menyusun teks pemberitahuan pesanan untuk kasir. |
| `buat_struk(...)` | Menyusun teks struk belanja. |
| `proses_pembayaran(keranjang, bayar)` | Memvalidasi keranjang dan uang bayar, membuat struk, mengurangi stok, lalu mengosongkan keranjang. Mengembalikan `(berhasil, struk_atau_pesan_error)`. |

### Data Menu Awal

| Kode | Produk | Jenis | Harga | Stok | Promo |
|---|---|---|---|---|---|
| P01 | Telur 1 kg | Harian | Rp29.000 | 20 | - |
| P02 | Roti Tawar | Harian | Rp16.000 | 10 | - |
| P03 | Susu Segar | Harian | Rp20.000 | 12 | 15% |
| P04 | Beras 5 kg | Jangka Panjang | Rp75.000 | 15 | - |
| P05 | Minyak Goreng 1 L | Jangka Panjang | Rp19.000 | 25 | - |
| P06 | Mie Instan | Jangka Panjang | Rp3.500 | 100 | - |

---

## 🖥️ Alur Penggunaan

1. **Login** memakai akun demo atau daftar akun baru.
2. Di tab **🛒 Kasir & Transaksi**, cari atau filter produk, atur jumlah, lalu klik **+ Tambah**.
3. Cek keranjang, diskon, dan total pada panel di sebelah kanan.
4. Isi **Nominal Uang Bayar** (atau pakai tombol cepat), lalu klik **PROSES PEMBAYARAN**.
5. Struk muncul dan bisa diunduh. Stok berkurang otomatis dan omzet bertambah.
6. Di tab **📦 Kelola Stok & Menu**, tambah stok atau daftarkan produk baru.
7. Klik **Keluar** untuk mengakhiri sesi.

---

## 📚 Konsep Pemrograman yang Dipakai

- **OOP**: class, objek, *inheritance* (`ProdukDiskon`), dan *method overriding* (`harga_akhir`)
- **Struktur data**: list (keranjang), dictionary (menu, akun), tuple (`JENIS_PRODUK`)
- **Percabangan**: `if-elif-else` untuk diskon, kategori harga, dan validasi
- **Perulangan**: `for` untuk menelusuri menu dan keranjang
- **Fungsi & modul**: pemisahan `logika.py` dan `app.py` dengan `import`
- **Rekursi**: `hitung_total`
- **Validasi input**: jumlah harus bilangan bulat > 0, stok mencukupi, uang bayar cukup

---

## ⚠️ Batasan

- Data (menu, stok, akun, omzet) disimpan di `st.session_state`, jadi **hilang saat halaman dimuat ulang atau sesi berakhir**. Belum ada database.
- Password disimpan apa adanya di memori untuk keperluan demo dan **tidak dienkripsi**. Jangan dipakai untuk data sungguhan.
- Penambahan stok pada tab Kelola Stok saat ini hanya +5 per klik.

## 🔭 Pengembangan Selanjutnya

- Penyimpanan permanen (SQLite atau file CSV/JSON)
- Hash password dan pembedaan hak akses `admin` dan `kasir`
- Riwayat transaksi dan laporan penjualan harian
- Edit dan hapus produk, serta input stok bebas

---

## 👥 Tim Pengembang

| Nama | Peran |
|---|---|
| Muhammad Ihsan Annazhimi | Analis dan Perancang |
| Muhammad Hadid Mubarok | Pengembang Logika |
| An Bahri Kamal | Pengembang Antarmuka dan Deploy |
| Thoifattan Faiz Ramadhan | Penguji dan Dokumentasi |

Proyek Akhir Dasar-Dasar Pemrograman, Teknik Informatika, STT-NF.
