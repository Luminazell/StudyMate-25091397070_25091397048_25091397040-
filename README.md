# StudyMate

StudyMate adalah aplikasi web pengelola aktivitas akademik mahasiswa. Aplikasi ini membantu
mengatur jadwal kuliah, tugas, ujian, target belajar, dan sesi belajar dalam satu platform
yang rapi dan mudah digunakan.

Dibangun dengan **Python**, **Flask**, **SQLite**, dan **Jinja2**, dengan penerapan konsep
**Object-Oriented Programming (OOP)**: encapsulation, inheritance, dan polymorphism.

## Fitur

- Registrasi dan login pengguna dengan kata sandi yang di-hash.
- Dashboard berisi ringkasan tugas, ujian, target, jadwal hari ini, dan jam belajar.
- Kelola jadwal kuliah mingguan: tambah, tandai selesai, dan hapus.
- Kelola tugas dengan deadline dan prioritas.
- Kelola jadwal ujian dengan tanggal, jam, dan ruang.
- Target belajar dengan progres jam dan pembaruan progres otomatis.
- Pencatatan sesi belajar beserta durasi dan catatan.
- Timer belajar: atur durasi jam/menit, lalu mulai, jeda, lanjutkan, atau akhiri lebih awal;
  tetap berjalan saat pindah halaman lewat widget mengambang, sesi otomatis tersimpan saat
  durasi terpenuhi, dan waktu jeda tidak dihitung.
- Streak belajar: menghitung hari belajar berturut-turut, rekor terbaik, dan total hari aktif.
- Achievement otomatis: delapan lencana terbuka saat target, streak, sesi, atau tugas tercapai.
- Prioritas otomatis tugas berdasarkan kedekatan deadline dan tingkat prioritas, lengkap dengan
  alasan dan opsi urutan di halaman Tugas.
- Halaman statistik: total jam belajar, grafik 7 hari, persentase penyelesaian, dan progres lencana.
- Tandai aktivitas selesai, aktifkan kembali, dan hapus aktivitas.
- Tampilan responsif untuk desktop, tablet, dan ponsel.

## Tema Tampilan

Tampilan "Buku Kotak": kertas berpetak dengan garis margin merah dan lubang jilid, tinta biru,
stabilo kuning untuk menu aktif, kalender sobek di dashboard, dan sticky note untuk jam belajar.
Font Bricolage Grotesque disertakan di `static/fonts/` sehingga tampil sama tanpa internet.

## Menjalankan Cepat (Windows)

Klik dua kali `jalankan.bat`. Skrip membuat virtual environment, memasang dependensi,
menjalankan server, lalu membuka browser ke `http://127.0.0.1:5000`.

## Struktur Proyek

```text
StudyMate/
|
+-- app.py
+-- database.py
+-- requirements.txt
|
+-- models/
|   +-- __init__.py
|   +-- user.py
|   +-- aktivitas.py
|   +-- tugas.py
|   +-- ujian.py
|   +-- jadwal.py
|   +-- target_belajar.py
|   +-- study_session.py
|   +-- streak.py
|   +-- achievement.py
|   +-- prioritas.py
|
+-- templates/
|   +-- base.html
|   +-- login.html
|   +-- register.html
|   +-- dashboard.html
|   +-- jadwal.html
|   +-- tugas.html
|   +-- ujian.html
|   +-- target.html
|   +-- statistik.html
|   +-- achievement.html
|   +-- timer.html
|
+-- static/
|   +-- css/
|   |   +-- style.css
|   +-- js/
|       +-- script.js
|       +-- timer.js
|
+-- instance/
|   +-- studymate.db
|
+-- README.md
```

## Penerapan Konsep OOP

### 1. Encapsulation

- `models/aktivitas.py` menyimpan data internal seperti `_judul`, `_status`, `_deskripsi`,
  dan `_user_id`. Akses data dilakukan melalui `@property` dan `@setter` yang memvalidasi
  input. Contoh: judul tidak boleh kosong.
- `models/user.py` menyimpan kata sandi pada atribut privat `__password`. Kata sandi tidak
  pernah dibaca langsung dari luar kelas; verifikasi dilakukan lewat `cek_password()`.
- `database.py` membungkus koneksi SQLite di dalam kelas `Database` dengan pola singleton
  dan method `execute`, `fetchone`, serta `fetchall`.
- Setiap subclass memvalidasi field khususnya sendiri, misalnya prioritas tugas, durasi sesi
  belajar, dan target jam yang harus lebih dari nol.

### 2. Inheritance

Semua jenis aktivitas mewarisi kelas abstrak `Aktivitas`:

```text
Aktivitas (abstract)
|-- Tugas
|-- Ujian
|-- Jadwal
|-- TargetBelajar
`-- StudySession
```

Kelas induk menyediakan data dan perilaku umum: judul, deskripsi, status, penyimpanan ke
tabel `aktivitas`, penandaan selesai, dan penghapusan. Subclass hanya perlu mengurus data
khususnya masing-masing.

### 3. Polymorphism

- Setiap subclass mengimplementasikan properti abstrak `ringkasan` dan `warna` dengan cara
  berbeda, tetapi dipanggil dengan antarmuka yang sama.
- Fungsi `ambil_semua_aktivitas()` menggabungkan objek `Tugas`, `Ujian`, `Jadwal`,
  `TargetBelajar`, dan `StudySession` ke dalam satu daftar. Dashboard lalu memanggil
  `item.label`, `item.icon`, `item.warna`, dan `item.ringkasan` tanpa perlu mengetahui tipe
  konkretnya.
- Method `simpan()` memiliki implementasi berbeda di setiap subclass, namun dipanggil
  melalui nama method yang sama.

### 4. Fitur pendukung

- `StreakBelajar` menghitung streak berjalan dan rekor dari kumpulan objek `StudySession`.
- `Achievement` menyimpan definisi lencana sebagai data kelas dan mengevaluasi syaratnya
  secara otomatis setelah sesi, target, atau status tugas berubah.
- `PrioritasOtomatis` mengubah objek `Tugas` menjadi urutan kerja dengan skor, level, dan alasan.

## Instalasi

1. Pastikan Python 3.9 atau lebih baru sudah terpasang.
2. Buat dan aktifkan virtual environment (opsional tetapi disarankan):

   ```bash
   python -m venv venv
   venv\Scripts\activate
   ```

3. Instal dependensi:

   ```bash
   pip install -r requirements.txt
   ```

4. Jalankan aplikasi:

   ```bash
   python app.py
   ```

5. Buka `http://127.0.0.1:5000` di browser, lalu daftar akun baru.

Database `instance/studymate.db` dibuat otomatis saat aplikasi pertama kali dijalankan.
Struktur tabel didefinisikan di `database.py`.

## Alur Penggunaan

1. Buat akun melalui halaman **Daftar**.
2. Tambahkan jadwal kuliah, tugas, ujian, dan target belajar dari menu yang tersedia.
3. Catat sesi belajar di halaman **Statistik** setelah selesai belajar; streak dan achievement
   akan diperbarui otomatis.
4. Pantau deadline dan progres melalui **Dashboard**, **Tugas**, **Target Belajar**, dan
   **Statistik**.
5. Gunakan tab **Prioritas otomatis** di halaman **Tugas** untuk mengerjakan tugas paling mendesak
   lebih dulu.
6. Buka menu **Achievement** untuk melihat lencana yang sudah terbuka dan progresnya.
7. Tandai aktivitas yang sudah selesai agar statistik penyelesaian ikut diperbarui.

## Catatan Pengembangan

- Data disimpan secara lokal di SQLite sehingga tidak memerlukan server database terpisah.
- `app.config["SECRET_KEY"]` dapat diganti melalui environment variable `SECRET_KEY`
  sebelum dijalankan di lingkungan produksi.
- Halaman statistik dan dashboard dihitung langsung dari data pengguna yang sedang login.

