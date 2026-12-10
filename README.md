# BudgetBuddy

**Kelompok 12 AOL Software Engineering — BINUS University Anggrek**

BudgetBuddy adalah aplikasi pengelola keuangan pribadi yang membantu kamu mencatat pemasukan, pengeluaran, dan jadwal tagihan dengan cepat dalam tampilan neobank modern (**Cobalt & Coral Bento**).

## Live App

- **Aplikasi Web (Streamlit):** https://budgetbuddybeta.streamlit.app/
- **Akun Demo:** klik tombol **Coba Akun Demo** di halaman login (`demo` / `demo123`)

## Preview Tampilan

![BudgetBuddy App Preview](assets/budgetbuddy-app-preview.jpg)

## Fitur Utama

### 1. BudgetBuddyApp (`BudgetBuddyApp/`)
- **Saldo Saat Ini & Grafik Arus Kas**: Kartu saldo Cobalt-Indigo dengan toggle *Sembunyikan/Tampilkan* saldo bersanding langsung dengan grafik donat *Pendapatan vs Pengeluaran*.
- **4 Kartu Budget Otomatis**: Pengeluaran otomatis dikelompokkan ke *Makan & Harian*, *Transportasi*, *Tagihan & Utilitas*, serta *Hiburan & Lainnya* lengkap dengan persentase dan bar progres.
- **Catat Cepat**: Input *Pengeluaran*, *Pendapatan*, dan *Tagihan* langsung dari satu panel di layar utama.
- **Riwayat Transaksi & Ekspor CSV**: Filter periode bulanan, pencarian transaksi, hapus entri, dan unduh rekap CSV.
- **Catatan Tagihan**: Penanda hitung mundur jatuh tempo (`H-3`, `Terlambat`, `Lunas`) dengan tombol **Lunas** 1-klik yang otomatis mencatat pengeluaran.

### 2. BudgetBuddyWebsite (`BudgetBuddyWebsite/`)
- Landing page multi-halaman (`index.html`, `about.html`, `service.html`, `why.html`, `team.html`) yang selaras dengan desain aplikasi.
- Dilengkapi preview interaktif aplikasi pada bagian Hero, profil tim Kelompok 12, dan tautan langsung ke live app.

## Menjalankan Secara Lokal

### BudgetBuddyApp (Streamlit)
```bash
cd BudgetBuddyApp
pip install -r requirements.txt
streamlit run budgetbuddyapp.py
```

### BudgetBuddyWebsite
Cukup buka file `BudgetBuddyWebsite/index.html` langsung di browser.
