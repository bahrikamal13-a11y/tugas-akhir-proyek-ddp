"""Logika aplikasi Kasir UMKM Sederhana (tanpa input/print)."""

DISKON_PERSEN = 10
BATAS_DISKON = 100_000
JENIS_PRODUK = ("Harian", "Jangka Panjang")   # tuple: datanya tetap


class Produk:
    """Satu produk pangan."""

    def __init__(self, kode, nama, jenis, harga, stok):
        self.kode = kode
        self.nama = nama
        self.jenis = jenis
        self.harga = harga
        self.stok = stok

    def harga_akhir(self):
        """Harga jual per satuan."""
        return self.harga

    def kategori_harga(self):
        """Klasifikasi harga produk."""
        if self.harga_akhir() < 10_000:
            return "Murah"
        elif self.harga_akhir() <= 30_000:
            return "Sedang"
        return "Mahal"

    def kurangi_stok(self, jumlah):
        self.stok -= jumlah


class ProdukDiskon(Produk):
    """Produk promo (inheritance dari Produk)."""

    def __init__(self, kode, nama, jenis, harga, stok, potongan):
        super().__init__(kode, nama, jenis, harga, stok)
        self.potongan = potongan   # dalam persen

    def harga_akhir(self):
        return self.harga - self.harga * self.potongan // 100


class Keranjang:
    """Daftar pesanan satu pelanggan."""

    def __init__(self):
        self.isi = []   # list of dict: {"produk": Produk, "jumlah": int}

    def cari(self, kode):
        for item in self.isi:
            if item["produk"].kode == kode:
                return item
        return None

    def tambah(self, produk, jumlah):
        """Tambah pesanan. Mengembalikan (berhasil, pesan)."""
        if not isinstance(jumlah, int) or jumlah <= 0:
            return False, "Jumlah harus bilangan bulat lebih dari 0."
        item = self.cari(produk.kode)
        sudah_dipesan = item["jumlah"] if item else 0
        if sudah_dipesan + jumlah > produk.stok:
            return False, f"Stok {produk.nama} tidak cukup (sisa {produk.stok})."
        if item:
            item["jumlah"] += jumlah
        else:
            self.isi.append({"produk": produk, "jumlah": jumlah})
        return True, f"{jumlah} {produk.nama} masuk keranjang."

    def hapus(self, kode):
        item = self.cari(kode)
        if item is None:
            return False
        self.isi.remove(item)
        return True

    def jumlah_barang(self):
        total = 0
        for item in self.isi:
            total += item["jumlah"]
        return total


def buat_menu():
    """Data awal, disimpan dalam dictionary {kode: Produk}."""
    daftar = [
        Produk("P01", "Telur 1 kg", "Harian", 29_000, 20),
        Produk("P02", "Roti Tawar", "Harian", 16_000, 10),
        ProdukDiskon("P03", "Susu Segar", "Harian", 20_000, 12, 15),
        Produk("P04", "Beras 5 kg", "Jangka Panjang", 75_000, 15),
        Produk("P05", "Minyak Goreng 1 L", "Jangka Panjang", 19_000, 25),
        Produk("P06", "Mie Instan", "Jangka Panjang", 3_500, 100),
    ]
    menu = {}
    for produk in daftar:
        menu[produk.kode] = produk
    return menu


def kelompokkan_produk(menu):
    """Klasifikasi produk berdasarkan jenis: {jenis: [Produk, ...]}."""
    kelompok = {}
    for jenis in JENIS_PRODUK:
        kelompok[jenis] = []
    for produk in menu.values():
        kelompok[produk.jenis].append(produk)
    return kelompok


def hitung_total(isi, indeks=0):
    """Total harga keranjang secara rekursif."""
    if indeks == len(isi):          # basis: semua item sudah dihitung
        return 0
    item = isi[indeks]
    subtotal = item["produk"].harga_akhir() * item["jumlah"]
    return subtotal + hitung_total(isi, indeks + 1)


def hitung_diskon(total):
    if total >= BATAS_DISKON:
        return total * DISKON_PERSEN // 100
    return 0


def pesan_ke_kasir(keranjang):
    """Teks pemberitahuan semua pesanan untuk kasir."""
    baris = ["=== PESANAN BARU UNTUK KASIR ==="]
    for item in keranjang.isi:
        baris.append(f"- {item['produk'].nama} x {item['jumlah']}")
    baris.append(f"Jumlah barang: {keranjang.jumlah_barang()}")
    return "\n".join(baris)


def buat_struk(keranjang, total, diskon, bayar):
    baris = ["========= STRUK BELANJA ========="]
    for item in keranjang.isi:
        produk, jumlah = item["produk"], item["jumlah"]
        harga = produk.harga_akhir()
        baris.append(f"{produk.nama}\n  {jumlah} x Rp{harga:,} = Rp{jumlah * harga:,}")
    baris.append("---------------------------------")
    baris.append(f"Total     : Rp{total:,}")
    baris.append(f"Diskon    : Rp{diskon:,}")
    baris.append(f"Harus byr : Rp{total - diskon:,}")
    baris.append(f"Bayar     : Rp{bayar:,}")
    baris.append(f"Kembalian : Rp{bayar - (total - diskon):,}")
    baris.append("========= TERIMA KASIH ==========")
    return "\n".join(baris)


def proses_pembayaran(keranjang, bayar):
    """Eksekusi pesanan. Mengembalikan (berhasil, struk atau pesan error)."""
    if not keranjang.isi:
        return False, "Keranjang masih kosong."
    total = hitung_total(keranjang.isi)
    diskon = hitung_diskon(total)
    if bayar < total - diskon:
        return False, f"Uang kurang Rp{total - diskon - bayar:,}."
    struk = buat_struk(keranjang, total, diskon, bayar)
    for item in keranjang.isi:
        item["produk"].kurangi_stok(item["jumlah"])
    keranjang.isi.clear()
    return True, struk
