# 📸 Konverter Pas Foto 3x4 Pro (Smart Crop Edition)

Aplikasi desktop berbasis Python untuk mengonversi foto biasa menjadi pas foto ukuran 3x4 cm secara otomatis. Aplikasi ini dilengkapi dengan fitur penghapusan background berbasis AI dan sistem _Smart Crop_ yang memastikan posisi subjek tetap proporsional meskipun foto asli tidak berada di tengah.

## ✨ Fitur Utama

- **Drag & Drop Interface:** Cukup tarik (drag) file foto atau satu folder penuh ke dalam aplikasi.
- **AI Background Removal:** Menggunakan library `rembg` untuk menghapus latar belakang secara otomatis dan rapi.
- **Smart Crop & Auto-Scale:**
- Mendeteksi subjek secara otomatis.
- Melakukan _scaling_ agar lebar bahu/badan memenuhi frame 3x4 (tidak ada ruang kosong di kiri-kanan).
- Mengatur komposisi vertikal secara otomatis.

- **Dukungan Format Luas:** Mendukung **JPG, PNG, WEBP**, dan **HEIC** (iPhone/iPad).
- **Pilihan Background:**
- Biru (Standar)
- Merah (Standar)
- Custom Color (Pilih warna sendiri via Color Picker)

- **High Resolution Output:** Hasil foto disimpan dalam resolusi tinggi (lebar dasar 1200px) siap cetak.
- **Batch Processing:** Mampu memproses ratusan foto sekaligus tanpa memekukan antarmuka (GUI) berkat _multithreading_.

## 🛠️ Persiapan & Instalasi

Pastikan Python 3.8+ sudah terinstall di komputer kamu.

### 1. Install Library

Jalankan perintah berikut di Terminal atau Command Prompt untuk menginstal dependensi yang dibutuhkan:

```bash
pip install tkdnd2 rembg pillow pillow-heif numpy

```

> **Catatan:** Jika pengguna Windows mengalami masalah dengan `tkdnd2`, pastikan TCL/TK sudah terinstall (biasanya sudah termasuk saat install Python).

## 🚀 Cara Penggunaan

1. **Jalankan Aplikasi:**
   Buka terminal dan jalankan script utama:

```bash
python nama_file_kamu.py

```

2. **Pilih Warna Background:**
   Pilih opsi **Biru**, **Merah**, atau **Custom** (pilih warna sesuka hati).
3. **Drag & Drop:**
   Seret file foto atau folder yang berisi foto ke area kotak **"Area Drop"**.
4. **Tunggu Proses:**

- Aplikasi akan memproses foto satu per satu.
- _Progress bar_ akan berjalan.

5. **Cek Hasil:**
   Setelah selesai, foto hasil konversi akan tersimpan otomatis di dalam folder baru bernama `Output_PasFoto` yang terletak di lokasi yang sama dengan foto aslimu.

## ⚠️ Catatan Penting (First Run)

Saat aplikasi dijalankan untuk **pertama kalinya** dan melakukan proses konversi, aplikasi mungkin akan terlihat diam beberapa saat (tergantung kecepatan internet).

Hal ini **NORMAL**. Library `rembg` sedang mengunduh model AI (u2net) berukuran sekitar **~100MB - 170MB** ke dalam cache sistem. Proses selanjutnya akan berjalan sangat cepat dan offline.

## ⚙️ Logika Teknis (Smart Crop)

Berbeda dengan crop tengah biasa, aplikasi ini menggunakan logika berikut:

1. **Segmentasi:** Menghapus background asli.
2. **Bounding Box:** Mencari batas piksel subjek (menghiraukan area transparan).
3. **Scaling:** Membesarkan/mengecilkan subjek agar lebarnya pas dengan lebar kanvas 3x4 (1200px).
4. **Positioning:** Menempelkan subjek mulai dari sisi bawah (bottom-aligned) untuk memastikan bagian dada/bahu terlihat penuh, lalu memotong bagian atas jika terlalu tinggi.

## 📋 Requirements

- Python 3.x
- tkinterdnd2
- Pillow (PIL)
- pillow-heif
- rembg

---

_Dibuat dengan ❤️ menggunakan Python_
