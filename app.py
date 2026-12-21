import streamlit as st

from logika import (
    BATAS_DISKON,
    DISKON_PERSEN,
    JENIS_PRODUK,
    Keranjang,
    Produk,
    ProdukDiskon,
    buat_menu,
    hitung_diskon,
    hitung_total,
    kelompokkan_produk,
    pesan_ke_kasir,
    proses_pembayaran,
)

# ==========================================
# KONSTANTA APLIKASI & AKUN DEMO
# ==========================================
AKUN_DEFAULT = {
    "admin": "admin123",
    "kasir": "kasir123",
}

NOMINAL_CEPAT = (100_000, 200_000)


# ==========================================
# CLASS ANTARMUKA PENGGUNA (UI)
# ==========================================
class TampilanKasir:
    """Mengelola halaman beranda, kasir, stok, serta login/daftar."""

    def __init__(self) -> None:
        self._inisialisasi_state()
        self.menu: dict[str, Produk] = st.session_state.menu
        self.keranjang: Keranjang = st.session_state.keranjang

    def _inisialisasi_state(self) -> None:
        default_state = {
            "akun_kasir": dict(AKUN_DEFAULT),
            "sudah_login": False,
            "username_aktif": "",
            "halaman": "beranda",
            "menu": buat_menu(),
            "keranjang": Keranjang(),
            "struk_terakhir": None,
            "total_omzet": 0,
            "jumlah_transaksi": 0,
            "uang_bayar": 0,
        }
        for kunci, nilai in default_state.items():
            if kunci not in st.session_state:
                st.session_state[kunci] = nilai

        # Reset sebelum widget number_input dibuat agar tidak memicu error state
        if st.session_state.get("reset_uang_bayar", False):
            st.session_state.uang_bayar = 0
            st.session_state.reset_uang_bayar = False

    @staticmethod
    def _set_uang_bayar(nominal: int) -> None:
        st.session_state.uang_bayar = nominal

    @staticmethod
    def _buka_halaman(nama_halaman: str) -> None:
        st.session_state.halaman = nama_halaman

    # ------------------------------------------
    # HEADER BERANDA & TOMBOL LOGIN KANAN ATAS
    # ------------------------------------------
    def tampilkan_header(self) -> None:
        col_judul, col_kanan = st.columns([4, 1], vertical_alignment="center")

        with col_judul:
            st.title("🧾 Sistem Kasir UMKM Sederhana")
            st.caption(
                f"POS Pangan • Promo min. belanja Rp{BATAS_DISKON:,} "
                f"diskon {DISKON_PERSEN}%"
            )

        with col_kanan:
            if st.session_state.sudah_login:
                st.caption(f"👤 **{st.session_state.username_aktif.title()}**")
                if st.button("Keluar", key="btn_logout", width="stretch"):
                    st.session_state.sudah_login = False
                    st.session_state.username_aktif = ""
                    st.session_state.halaman = "beranda"
                    st.session_state.reset_uang_bayar = True
                    st.rerun()
            else:
                st.button(
                    "🔐 Login",
                    key="btn_buka_login",
                    type="primary",
                    on_click=self._buka_halaman,
                    args=("login",),
                    width="stretch",
                )

        m1, m2, m3 = st.columns(3)
        m1.metric("Item di Keranjang", f"{self.keranjang.jumlah_barang()} Barang", border=True)
        m2.metric("Total Transaksi", f"{st.session_state.jumlah_transaksi} Trx", border=True)
        m3.metric("Total Omzet", f"Rp{st.session_state.total_omzet:,}", border=True)

        st.divider()

    # ------------------------------------------
    # HALAMAN LOGIN & DAFTAR AKUN
    # ------------------------------------------
    def tampilkan_halaman_login(self) -> None:
        col_kembali, _ = st.columns([1, 4])
        with col_kembali:
            st.button(
                "← Kembali ke Beranda",
                key="btn_kembali_beranda",
                on_click=self._buka_halaman,
                args=("beranda",),
                width="stretch",
            )

        _, col_tengah, _ = st.columns([1, 2, 1])
        with col_tengah:
            with st.container(border=True):
                st.subheader("🔐 Akun Kasir")
                st.caption("Masuk atau buat akun baru untuk mengelola stok dan produk.")

                tab_login, tab_daftar = st.tabs(["Login", "Daftar Akun"])
                with tab_login:
                    self._tampilkan_form_login()
                with tab_daftar:
                    self._tampilkan_form_register()

    def _tampilkan_form_login(self) -> None:
        with st.form("form_login", clear_on_submit=False):
            username = st.text_input(
                "Username",
                placeholder="Masukkan username",
                key="input_login_user",
            )
            password = st.text_input(
                "Password",
                type="password",
                placeholder="Masukkan password",
                key="input_login_pass",
            )
            submit_login = st.form_submit_button(
                "Masuk ke Kasir",
                type="primary",
                width="stretch",
            )

            if submit_login:
                user_clean = username.strip().lower()
                if not user_clean or not password:
                    st.error("Username dan password wajib diisi.")
                elif st.session_state.akun_kasir.get(user_clean) == password:
                    st.session_state.sudah_login = True
                    st.session_state.username_aktif = user_clean
                    st.session_state.halaman = "beranda"
                    st.rerun()
                else:
                    st.error("Username atau password salah.")

        with st.expander("Lupa Password? Lihat Akun Demo"):
            st.markdown(
                "- `admin` / `admin123`\n"
                "- `kasir` / `kasir123`"
            )

    def _tampilkan_form_register(self) -> None:
        with st.form("form_register", clear_on_submit=True):
            user_baru = st.text_input(
                "Username Baru",
                placeholder="Contoh: kasir2",
                key="reg_user",
            )
            pass_baru = st.text_input(
                "Password",
                type="password",
                placeholder="Minimal 4 karakter",
                key="reg_pass",
            )
            pass_konfirm = st.text_input(
                "Konfirmasi Password",
                type="password",
                placeholder="Ulangi password",
                key="reg_pass2",
            )
            submit_reg = st.form_submit_button(
                "Buat Akun Kasir",
                type="primary",
                width="stretch",
            )

            if submit_reg:
                u_clean = user_baru.strip().lower()
                if not u_clean or not pass_baru:
                    st.error("Semua kolom wajib diisi.")
                elif u_clean in st.session_state.akun_kasir:
                    st.error(f"Username `{u_clean}` sudah terdaftar.")
                elif len(pass_baru) < 4:
                    st.error("Password minimal 4 karakter.")
                elif pass_baru != pass_konfirm:
                    st.error("Konfirmasi password tidak cocok.")
                else:
                    st.session_state.akun_kasir[u_clean] = pass_baru
                    st.success(f"Akun `{u_clean}` berhasil dibuat. Silakan login.")

    # ------------------------------------------
    # TAB 1: KASIR & TRANSAKSI
    # ------------------------------------------
    def tampilkan_tab_kasir(self) -> None:
        col_katalog, col_checkout = st.columns([1.45, 1], gap="medium")
        with col_katalog:
            self._tampilkan_katalog()
        with col_checkout:
            self._tampilkan_keranjang_dan_bayar()

    def _tampilkan_katalog(self) -> None:
        with st.container(border=True):
            st.subheader("📋 Katalog Produk Pangan")

            kelompok = kelompokkan_produk(self.menu)
            opsi_filter = ["Semua"] + list(JENIS_PRODUK)

            f1, f2 = st.columns([1.25, 1], vertical_alignment="center")
            with f1:
                filter_jenis = st.radio(
                    "Jenis Produk",
                    opsi_filter,
                    horizontal=True,
                    label_visibility="collapsed",
                    key="filter_jenis",
                )
            with f2:
                kata_kunci = st.text_input(
                    "Cari Produk",
                    placeholder="Cari nama atau kode (P01)...",
                    label_visibility="collapsed",
                    key="cari_produk",
                )

            daftar_produk = (
                list(self.menu.values())
                if filter_jenis == "Semua"
                else kelompok.get(filter_jenis, [])
            )

            keyword = kata_kunci.strip().lower()
            if keyword:
                daftar_produk = [
                    p
                    for p in daftar_produk
                    if keyword in p.nama.lower() or keyword in p.kode.lower()
                ]

            if not daftar_produk:
                st.info("Produk tidak ditemukan untuk filter tersebut.")
                return

            grid = st.columns(2)
            for idx, produk in enumerate(daftar_produk):
                with grid[idx % 2]:
                    self._tampilkan_kartu_produk(produk)

    def _tampilkan_kartu_produk(self, produk: Produk) -> None:
        is_diskon = isinstance(produk, ProdukDiskon)
        ikon_stok = "🟢" if produk.stok > 5 else ("🟡" if produk.stok > 0 else "🔴")
        habis = produk.stok <= 0
        batas_qty = max(1, produk.stok)
        kunci_qty = f"qty_input_{produk.kode}"

        if kunci_qty in st.session_state and st.session_state[kunci_qty] > batas_qty:
            st.session_state[kunci_qty] = batas_qty

        with st.container(border=True):
            st.caption(f"{produk.kode} • {produk.jenis} • {produk.kategori_harga()}")
            st.markdown(f"**{produk.nama}**")

            if is_diskon:
                st.markdown(
                    f"~~Rp{produk.harga:,}~~ **Rp{produk.harga_akhir():,}** "
                    f":red[(-{produk.potongan}%)]"
                )
            else:
                st.markdown(f"**Rp{produk.harga_akhir():,}**")

            st.caption(f"{ikon_stok} Stok tersedia: {produk.stok} unit")

            c_qty, c_btn = st.columns([1, 1.4], vertical_alignment="center")
            with c_qty:
                qty_pilih = st.number_input(
                    "Jumlah",
                    min_value=1,
                    max_value=batas_qty,
                    value=1,
                    step=1,
                    key=kunci_qty,
                    label_visibility="collapsed",
                    disabled=habis,
                )
            with c_btn:
                if st.button(
                    "+ Tambah" if not habis else "Habis",
                    key=f"btn_add_{produk.kode}",
                    disabled=habis,
                    width="stretch",
                ):
                    berhasil, pesan = self.keranjang.tambah(produk, int(qty_pilih))
                    if berhasil:
                        st.toast(pesan, icon="✅")
                        st.rerun()
                    else:
                        st.warning(pesan)

    def _tampilkan_keranjang_dan_bayar(self) -> None:
        with st.container(border=True):
            st.subheader("🛒 Keranjang & Pembayaran")

            if not self.keranjang.isi:
                st.info(
                    "Keranjang masih kosong. Pilih jumlah dan klik **+ Tambah** "
                    "pada produk di sebelah kiri."
                )
            else:
                for item in list(self.keranjang.isi):
                    self._tampilkan_item_keranjang(item)
                self._tampilkan_ringkasan_pembayaran()

            if st.session_state.struk_terakhir:
                self._tampilkan_struk(st.session_state.struk_terakhir)

    def _tampilkan_item_keranjang(self, item: dict) -> None:
        produk: Produk = item["produk"]
        jumlah: int = item["jumlah"]
        harga_satuan = produk.harga_akhir()
        subtotal_item = harga_satuan * jumlah

        with st.container(border=True):
            c_nama, c_sub = st.columns([2, 1])
            c_nama.markdown(f"**{produk.nama}**")
            c_sub.markdown(f"**Rp{subtotal_item:,}**")
            st.caption(f"Rp{harga_satuan:,} × {jumlah}")

            c_min, c_jml, c_plus, c_hapus = st.columns(
                [1, 0.8, 1, 1],
                vertical_alignment="center",
            )
            with c_min:
                if st.button("−", key=f"kurang_{produk.kode}", width="stretch"):
                    if item["jumlah"] > 1:
                        item["jumlah"] -= 1
                    else:
                        self.keranjang.hapus(produk.kode)
                    st.rerun()
            with c_jml:
                st.markdown(f"**{jumlah}**", text_alignment="center")
            with c_plus:
                if st.button("+", key=f"tambah_{produk.kode}", width="stretch"):
                    ok, msg = self.keranjang.tambah(produk, 1)
                    if ok:
                        st.rerun()
                    else:
                        st.toast(msg, icon="⚠️")
            with c_hapus:
                if st.button("🗑️", key=f"hapus_{produk.kode}", width="stretch"):
                    self.keranjang.hapus(produk.kode)
                    st.rerun()

    def _tampilkan_ringkasan_pembayaran(self) -> None:
        total = hitung_total(self.keranjang.isi)
        diskon = hitung_diskon(total)
        harus_bayar = total - diskon

        if diskon > 0:
            st.success(
                f"Selamat! Anda mendapat diskon {DISKON_PERSEN}% sebesar **Rp{diskon:,}**"
            )
        else:
            st.info(
                f"Tambah belanja **Rp{BATAS_DISKON - total:,}** lagi untuk "
                f"diskon {DISKON_PERSEN}%!"
            )

        with st.container(border=True):
            r1_kiri, r1_kanan = st.columns([1.6, 1])
            r1_kiri.write(f"Total Belanja ({self.keranjang.jumlah_barang()} barang)")
            r1_kanan.write(f"Rp{total:,}")

            r2_kiri, r2_kanan = st.columns([1.6, 1])
            r2_kiri.write(f"Diskon ({DISKON_PERSEN}% min. Rp{BATAS_DISKON:,})")
            r2_kanan.write(f"- Rp{diskon:,}")

            st.divider()

            r3_kiri, r3_kanan = st.columns([1.6, 1])
            r3_kiri.markdown("### HARUS BAYAR")
            r3_kanan.markdown(f"### Rp{harus_bayar:,}")

        with st.expander("Lihat Pesanan untuk Kasir", expanded=False):
            st.code(pesan_ke_kasir(self.keranjang), language=None)

        st.caption("Pilih Nominal Cepat:")
        cols = st.columns(len(NOMINAL_CEPAT) + 1)
        cols[0].button(
            "Uang Pas",
            key="btn_pas",
            on_click=self._set_uang_bayar,
            args=(harus_bayar,),
            width="stretch",
        )
        for idx, nominal in enumerate(NOMINAL_CEPAT, start=1):
            cols[idx].button(
                f"Rp{nominal:,}",
                key=f"btn_quick_{nominal}",
                on_click=self._set_uang_bayar,
                args=(nominal,),
                width="stretch",
            )

        uang_bayar = st.number_input(
            "Nominal Uang Bayar (Rp)",
            min_value=0,
            step=5_000,
            key="uang_bayar",
        )

        if uang_bayar >= harus_bayar:
            st.success(f"Kembalian: **Rp{uang_bayar - harus_bayar:,}**")
        else:
            st.warning(f"Uang kurang **Rp{harus_bayar - uang_bayar:,}**")

        b_bayar, b_kosong = st.columns([2.2, 1])
        with b_bayar:
            if st.button(
                "PROSES PEMBAYARAN",
                key="btn_proses_bayar",
                type="primary",
                width="stretch",
            ):
                berhasil, hasil = proses_pembayaran(self.keranjang, int(uang_bayar))
                if berhasil:
                    st.session_state.struk_terakhir = hasil
                    st.session_state.total_omzet += harus_bayar
                    st.session_state.jumlah_transaksi += 1
                    st.session_state.reset_uang_bayar = True
                    st.rerun()
                else:
                    st.error(hasil)
        with b_kosong:
            if st.button(
                "Kosongkan",
                key="btn_kosongkan_keranjang",
                width="stretch",
            ):
                self.keranjang.isi.clear()
                st.session_state.reset_uang_bayar = True
                st.rerun()

    def _tampilkan_struk(self, struk_teks: str) -> None:
        st.divider()
        st.subheader("🖨️ Struk Belanja Terbaru")
        st.code(struk_teks, language=None)
        st.download_button(
            label="⬇️ Unduh Struk (.txt)",
            data=struk_teks,
            file_name="struk_belanja_umkm.txt",
            mime="text/plain",
            key="btn_unduh_struk",
            width="stretch",
        )

    # ------------------------------------------
    # TAB 2: KELOLA STOK & MENU
    # ------------------------------------------
    def tampilkan_tab_stok(self) -> None:
        if not st.session_state.sudah_login:
            with st.container(border=True):
                st.info(
                    "Silakan **Login** terlebih dahulu melalui tombol di kanan atas "
                    "untuk menambah stok atau mendaftarkan produk baru."
                )
                st.button(
                    "🔐 Login Sekarang",
                    key="btn_login_dari_stok",
                    type="primary",
                    on_click=self._buka_halaman,
                    args=("login",),
                )
            return

        col_daftar, col_tambah = st.columns([1.45, 1], gap="medium")
        with col_daftar:
            self._tampilkan_daftar_stok()
        with col_tambah:
            self._tampilkan_form_tambah_produk()

    def _tampilkan_daftar_stok(self) -> None:
        with st.container(border=True):
            st.subheader("📦 Manajemen Stok Produk")
            kelompok = kelompokkan_produk(self.menu)

            for jenis in JENIS_PRODUK:
                daftar = kelompok[jenis]
                st.markdown(f"#### Kategori: {jenis} ({len(daftar)} produk)")

                for produk in daftar:
                    promo_info = (
                        f" • Diskon {produk.potongan}%"
                        if isinstance(produk, ProdukDiskon)
                        else ""
                    )
                    ikon_stok = (
                        "🟢"
                        if produk.stok > 5
                        else ("🟡" if produk.stok > 0 else "🔴")
                    )

                    with st.container(border=True):
                        c_info, c_stok = st.columns([2.2, 1], vertical_alignment="center")
                        with c_info:
                            st.markdown(f"**{produk.nama}** `({produk.kode})`")
                            st.caption(
                                f"Harga: Rp{produk.harga_akhir():,} • "
                                f"{produk.kategori_harga()}{promo_info}"
                            )
                        with c_stok:
                            st.markdown(f"**{ikon_stok} Stok: {produk.stok}**")
                            if st.button(
                                "+5 Stok",
                                key=f"restock_{produk.kode}",
                                width="stretch",
                            ):
                                produk.stok += 5
                                st.toast(f"Stok {produk.nama} bertambah +5", icon="📦")
                                st.rerun()

                st.divider()

    def _tampilkan_form_tambah_produk(self) -> None:
        with st.container(border=True):
            st.subheader("➕ Tambah Produk ke Menu")

            with st.form("form_tambah_produk", clear_on_submit=True):
                kode_baru = st.text_input(
                    "Kode Produk",
                    placeholder="Contoh: P07",
                ).strip().upper()
                nama_baru = st.text_input(
                    "Nama Produk",
                    placeholder="Contoh: Gula Pasir 1 kg",
                ).strip()
                jenis_baru = st.selectbox("Jenis Produk", JENIS_PRODUK)
                harga_baru = st.number_input(
                    "Harga Normal (Rp)",
                    min_value=500,
                    step=500,
                    value=15_000,
                )
                stok_baru = st.number_input(
                    "Stok Awal",
                    min_value=1,
                    step=1,
                    value=20,
                )
                potongan_baru = st.number_input(
                    "Potongan Diskon Produk (%) — isi 0 jika normal",
                    min_value=0,
                    max_value=90,
                    step=5,
                    value=0,
                )
                simpan = st.form_submit_button(
                    "Simpan Produk",
                    type="primary",
                    width="stretch",
                )

                if simpan:
                    if not kode_baru or not nama_baru:
                        st.error("Kode dan nama produk wajib diisi.")
                    elif kode_baru in self.menu:
                        st.error(f"Kode `{kode_baru}` sudah terdaftar.")
                    else:
                        if potongan_baru > 0:
                            self.menu[kode_baru] = ProdukDiskon(
                                kode_baru,
                                nama_baru,
                                jenis_baru,
                                int(harga_baru),
                                int(stok_baru),
                                int(potongan_baru),
                            )
                        else:
                            self.menu[kode_baru] = Produk(
                                kode_baru,
                                nama_baru,
                                jenis_baru,
                                int(harga_baru),
                                int(stok_baru),
                            )
                        st.toast(f"Produk {nama_baru} berhasil ditambahkan!", icon="✅")
                        st.rerun()

    # ------------------------------------------
    # EKSEKUSI UTAMA
    # ------------------------------------------
    def jalankan(self) -> None:
        if st.session_state.halaman == "login":
            self.tampilkan_halaman_login()
            return

        self.tampilkan_header()

        tab_kasir, tab_stok = st.tabs(["🛒 Kasir & Transaksi", "📦 Kelola Stok & Menu"])
        with tab_kasir:
            self.tampilkan_tab_kasir()
        with tab_stok:
            self.tampilkan_tab_stok()


# ==========================================
# TITIK MASUK APLIKASI
# ==========================================
def main() -> None:
    st.set_page_config(
        page_title="Sistem Kasir UMKM Sederhana",
        page_icon="🧾",
        layout="wide",
        initial_sidebar_state="collapsed",
    )
    app = TampilanKasir()
    app.jalankan()


if __name__ == "__main__":
    main()