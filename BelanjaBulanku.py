import streamlit as st
from datetime import date

st.set_page_config(page_title="BelanjaBulanKu", page_icon="🛒", layout="wide")

# Penyimpanan data sementara (Session State)
for kunci, awal in {"belanja": [], "jadwal": [], "id_barang": 1}.items():
    st.session_state.setdefault(kunci, awal)

DAFTAR_KATEGORI = ["Sembako & Dapur", "Alat Mandi & Cuci", "Makanan & Minuman", "Lainnya"]
data = st.session_state.belanja

# Header
st.title("🛒 BelanjaBulanKu")
st.caption("Aplikasi Pencatat Kebutuhan dan Jadwal Belanja Bulanan")

menu = st.tabs(["🏠 Beranda", "📝 Daftar Belanja", "📁 Kategori Belanja", "📅 Jadwal Belanja"])
st.divider()

# ==========================================
# MENU 1: BERANDA
# ==========================================
with menu[0]:
    st.subheader("Ringkasan Belanja Bulan Ini")
    st.write("Pantau status belanjaanmu agar tidak ada kebutuhan yang terlewat.")

    total = len(data)
    sudah = sum(b["status"] for b in data)
    estimasi_biaya = sum(b["harga"] * b["jumlah"] for b in data)

    ringkasan = [("Total Item", f"{total} Barang"),
                 ("Sudah Dibeli", f"{sudah} Barang"),
                 ("Belum Dibeli", f"{total - sudah} Barang"),
                 ("Estimasi Total", f"Rp {estimasi_biaya:,}")]
    for kolom, (label, nilai) in zip(st.columns(4), ringkasan):
        kolom.metric(label, nilai)

    st.divider()
    st.subheader("Daftar Kebutuhan Saat Ini")
    if total > 0:
        with st.container(border=True):
            for b in data:
                col_a, col_b, col_c = st.columns([3, 2, 2])
                col_a.write(f"**{b['nama']}** ({b['jumlah']} pcs)")
                col_b.write(f"Kategori: {b['kategori']}")
                col_c.write("✅ Sudah Dibeli" if b["status"] else "⏳ Belum Dibeli")
    else:
        st.info("Belum ada daftar belanja. Silakan tambah barang di menu 'Daftar Belanja'.")

# ==========================================
# MENU 2: DAFTAR BELANJA
# ==========================================
with menu[1]:
    st.subheader("Kelola Daftar Belanja")

    with st.expander("➕ Tambah Barang Baru", expanded=True):
        with st.form("form_tambah_barang", clear_on_submit=True):
            col1, col2 = st.columns(2)
            nama_barang = col1.text_input("Nama Barang", placeholder="Contoh: Beras 5kg")
            kategori_barang = col1.selectbox("Kategori", DAFTAR_KATEGORI)
            jumlah_barang = col2.number_input("Jumlah (pcs/pack)", min_value=1, value=1, step=1)
            harga_barang = col2.number_input("Perkiraan Harga Satuan (Rp)", min_value=0, value=10000, step=1000)

            if st.form_submit_button("Simpan ke Daftar"):
                if nama_barang != "":
                    data.append({"id": st.session_state.id_barang, "nama": nama_barang,
                                 "kategori": kategori_barang, "jumlah": jumlah_barang,
                                 "harga": harga_barang, "status": False})
                    st.session_state.id_barang += 1
                    st.success(f"Berhasil menambahkan '{nama_barang}'!")
                else:
                    st.warning("Nama barang tidak boleh kosong!")

    st.divider()
    st.subheader("Ceklis & Hapus Barang")

    if len(data) > 0:
        for i, item in enumerate(data):
            with st.container(border=True):
                c1, c2, c3, c4 = st.columns([3, 2, 2, 1])
                item["status"] = c1.checkbox(f"{item['nama']} ({item['jumlah']}x)",
                                             value=item["status"], key=f"cek_{item['id']}")
                c2.write(f"📁 {item['kategori']}")
                c3.write(f"Rp {item['harga'] * item['jumlah']:,}")
                if c4.button("Hapus", key=f"hapus_{item['id']}"):
                    data.pop(i)
                    st.rerun()
    else:
        st.info("Daftar belanja masih kosong.")

# ==========================================
# MENU 3: KATEGORI BELANJA
# ==========================================
with menu[2]:
    st.subheader("Filter Berdasarkan Kategori")
    pilih_kategori = st.selectbox("Pilih kategori yang ingin ditampilkan:", DAFTAR_KATEGORI, key="filter_kat")
    st.write(f"Menampilkan barang untuk kategori **{pilih_kategori}**:")

    cocok = [b for b in data if b["kategori"] == pilih_kategori]
    with st.container(border=True):
        for b in cocok:
            tanda = "✅" if b["status"] else "⬜"
            st.write(f"{tanda} **{b['nama']}** — Jumlah: {b['jumlah']} | Estimasi: Rp {b['harga'] * b['jumlah']:,}")
        if not cocok:
            st.write("Tidak ada barang di kategori ini.")

# ==========================================
# MENU 4: JADWAL BELANJA
# ==========================================
with menu[3]:
    st.subheader("Jadwal & Pengingat Belanja")
    col_kiri, col_kanan = st.columns([1, 2])

    with col_kiri:
        with st.container(border=True):
            st.write("**Buat Jadwal Baru**")
            tgl_belanja = st.date_input("Tanggal Belanja", min_value=date.today())
            tempat_belanja = st.text_input("Tempat / Toko", placeholder="Contoh: Supermarket / Pasar")
            catatan = st.text_area("Catatan Tambahan", placeholder="Contoh: Jangan lupa bawa tas belanja")

            if st.button("Tambah Jadwal"):
                if tempat_belanja != "":
                    st.session_state.jadwal.append(
                        {"tanggal": str(tgl_belanja), "tempat": tempat_belanja, "catatan": catatan})
                    st.success("Jadwal tersimpan!")
                else:
                    st.warning("Nama tempat harus diisi.")

    with col_kanan:
        st.write("**Daftar Jadwal Mendatang**")
        if len(st.session_state.jadwal) > 0:
            for idx, j in enumerate(st.session_state.jadwal):
                with st.container(border=True):
                    col_info, col_aksi = st.columns([4, 1])
                    col_info.write(f"📅 **Tanggal:** {j['tanggal']} | 📍 **Lokasi:** {j['tempat']}")
                    if j["catatan"] != "":
                        col_info.caption(f"Catatan: {j['catatan']}")
                    if col_aksi.button("Selesai", key=f"del_jadwal_{idx}"):
                        st.session_state.jadwal.pop(idx)
                        st.rerun()
        else:
            st.info("Belum ada jadwal belanja yang dibuat.")