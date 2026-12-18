# IoT Webcam Monitoring with Google Drive

## Deskripsi

Program Python untuk mengambil foto dari webcam secara otomatis, menyimpannya di komputer, lalu mengunggahnya ke folder Google Drive bernama `IoT Webcam Monitoring`. Foto pertama diambil langsung setelah autentikasi berhasil dan kamera siap. Setelah proses penyimpanan dan upload selesai, program menunggu 300 detik (5 menit) sebelum mengambil foto berikutnya.

Jarak waktu antarfoto mencakup waktu pemrosesan dan upload ditambah jeda 5 menit.

## Fitur

- Mengambil foto otomatis dari webcam index 0.
- Menyimpan foto JPG dengan nama unik di komputer.
- Mengunggah foto ke folder `IoT Webcam Monitoring` di Google Drive menggunakan nama file yang sama.
- Mengulang pengambilan foto setelah jeda 300 detik.
- Mempertahankan foto lokal jika upload gagal dan melanjutkan siklus berikutnya.
- Mencari folder tujuan dengan pagination dan membuatnya otomatis jika belum tersedia bagi aplikasi.
- Menampilkan waktu pengambilan, status penyimpanan dan upload, tahap proses, serta jenis exception saat terjadi kegagalan.
- Menghentikan program dengan Ctrl+C dan melepaskan kamera.

## Struktur Folder

```text
pertemuan 14/
├── main.py
├── auth_drive.py
├── upload_drive.py
├── test_webcam.py
├── requirements.txt
├── README.md
├── .gitignore
├── credentials/             # Lokal, tidak diunggah ke GitHub
│   └── credentials.json
├── token.json               # Dibuat setelah autentikasi berhasil
├── captures/                # Dibuat otomatis untuk menyimpan foto
└── .venv/                   # Virtual environment lokal
```

| File | Fungsi |
| --- | --- |
| `main.py` | Menjalankan siklus pengambilan foto, penyimpanan lokal, dan upload otomatis. |
| `auth_drive.py` | Mengelola autentikasi Google dan mengembalikan kredensial untuk Drive API. |
| `upload_drive.py` | Menyediakan `upload_photo()`, mencari atau membuat folder tujuan dengan pagination, mengunggah foto, dan melaporkan tahap kegagalan secara aman. |
| `test_webcam.py` | Pengujian webcam manual dengan preview; tekan S untuk menyimpan foto atau Q untuk keluar. |
| `requirements.txt` | Mencantumkan dependensi pihak ketiga yang perlu dipasang. |

## Persyaratan

- Windows dengan PowerShell.
- Python 3.12 beserta pip dan Python Launcher (`py`).
- Webcam yang dapat diakses sebagai kamera index 0.
- Akun Google dan koneksi internet.
- Project Google Cloud dengan Google Drive API aktif.
- OAuth Client ID bertipe Desktop app.

Pastikan izin kamera Windows aktif dan kamera tidak sedang digunakan aplikasi lain.

## Instalasi

Buka PowerShell dan masuk ke folder project:

```powershell
Set-Location "C:\Users\azhar\perkuliahan duniawi\semester 7\iot\pertemuan 14"
```

Jika `.venv` belum tersedia, buat menggunakan Python 3.12:

```powershell
py -3.12 -m venv .venv
```

Aktifkan virtual environment:

```powershell
.\.venv\Scripts\Activate.ps1
```

Jika aktivasi diblokir oleh kebijakan PowerShell dan kebijakan perangkat mengizinkannya, izinkan skrip hanya untuk sesi terminal ini, lalu ulangi aktivasi:

```powershell
Set-ExecutionPolicy -Scope Process -ExecutionPolicy RemoteSigned
.\.venv\Scripts\Activate.ps1
```

Pasang dependensi:

```powershell
python -m pip install -r requirements.txt
```

## Konfigurasi Google Drive

1. Buka [Google Cloud Console](https://console.cloud.google.com/) dan buat atau pilih project.
2. Buka **APIs & Services > Library**, cari **Google Drive API**, lalu aktifkan.
3. Konfigurasikan aplikasi di **Google Auth platform**: isi informasi aplikasi pada **Branding** dan tentukan **Audience**. Untuk aplikasi External dalam mode Testing, tambahkan akun Google yang akan dipakai sebagai test user.
4. Buka **Google Auth platform > Clients > Create Client**. Pilih tipe **Desktop app**, beri nama aplikasi, lalu buat client.
5. Unduh file JSON OAuth dan beri nama `credentials.json`.
6. Buat folder lokal berikut jika belum tersedia:

   ```powershell
   New-Item -ItemType Directory -Path .\credentials -Force
   ```

7. Tempatkan file yang diunduh pada `credentials/credentials.json`, bukan di root project. Jangan tempel isinya ke kode atau README.

Pada penggunaan pertama, browser akan terbuka untuk login dan persetujuan akses. Setelah berhasil, program menyimpan `token.json` di root project untuk digunakan kembali. Kode memakai izin `drive.file` untuk file yang dibuat atau diotorisasi melalui aplikasi. Folder yang dibuat manual dan belum diotorisasi dapat tidak terlihat oleh aplikasi. Folder tujuan yang sudah ada dan terlihat akan digunakan kembali; jika tidak ditemukan, aplikasi membuat folder baru dengan nama yang sama.

Referensi: [Panduan resmi Google Drive API untuk Python](https://developers.google.com/workspace/drive/api/quickstart/python).

## Cara Menjalankan

Dari folder project dengan `.venv` aktif, jalankan:

```powershell
python main.py
```

Program mengautentikasi Google Drive sebelum membuka webcam. Setelah kamera siap, foto pertama langsung diambil dan disimpan, kemudian diunggah melalui fungsi pada `upload_drive.py`. Setiap upload memakai autentikasi dan service Drive API v3 yang dikelola helper tersebut. Sebelum upload, program mencari folder tujuan, lalu memakai ID folder sebagai parent foto.

Terminal menampilkan tahap membuat service, mencari folder, membuat folder jika diperlukan, menyiapkan foto, mengunggah foto, dan membersihkan resource. Jika gagal, program menampilkan tahap dan kelas exception, misalnya `TimeoutError`. Untuk `HttpError`, status HTTP serta pesan dan alasan API yang dikenali aman ditampilkan; pesan lain disaring. Error cleanup dilaporkan terpisah agar tidak menutupi error utama.

Biarkan terminal terbuka selama monitoring. Tekan **Ctrl+C** untuk menghentikan program. Jika kamera tidak dapat dibuka atau frame gagal diambil, program menampilkan pesan dan berhenti. Jika upload gagal, foto lokal tetap tersedia dan program melanjutkan ke siklus berikutnya setelah jeda. Foto gagal upload tidak otomatis dicoba ulang.

## Penyimpanan Foto

Foto disimpan dalam folder `captures/` di samping `main.py`. Folder dibuat otomatis jika belum tersedia. Format nama file:

```text
webcam_YYYYMMDD_HHMMSS_microseconds.jpg
```

Waktu pada nama file mengikuti jam lokal komputer. Foto yang berhasil diunggah memakai nama yang sama di folder **IoT Webcam Monitoring** pada root My Drive akun yang digunakan untuk autentikasi. Foto lokal tetap tersedia di `captures/`, termasuk ketika upload gagal.

Pencarian folder menggunakan Google Drive API v3, mengecualikan folder di sampah, dan memeriksa halaman berikutnya melalui `nextPageToken` sampai folder ditemukan atau seluruh halaman selesai. Folder yang ditemukan digunakan kembali. Jika tidak ditemukan setelah pencarian selesai, program membuat folder secara otomatis. Jika pencarian dilaporkan belum lengkap, pembuatan folder dibatalkan.

Jeda 300 detik dimulai setelah proses penyimpanan dan percobaan upload selesai. Gangguan jaringan dapat memperpanjang waktu satu siklus.

**Catatan pengujian:** Berdasarkan laporan pengujian terbaru pengguna, dua siklus pengambilan dan upload foto berturut-turut berhasil. Hasil ini tidak menyatakan bahwa pengujian monitoring jangka panjang atau seluruh skenario kegagalan sudah dilakukan.

## Keamanan

**Jangan unggah `credentials.json`, `token.json`, atau foto hasil capture ke GitHub.** Jangan membagikan Client ID, Client Secret, token, atau isi file autentikasi melalui kode, log, screenshot, maupun dokumentasi.

Pertahankan aturan berikut di `.gitignore`:

```gitignore
.venv/
.venv-1/
credentials/
credentials.json
token.json
captures/
__pycache__/
*.pyc
```

Gunakan kredensial milik sendiri saat menyiapkan project pada komputer lain. `.gitignore` tidak melindungi file yang sudah terlanjur dilacak Git atau diunggah secara manual, jadi periksa daftar file sebelum publikasi.
