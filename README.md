# PetChill 🐼 

Proyek akhir **KELOMPOK 1** mata kuliah DDP 1 kelas E.

Teman belajar virtual untuk mahasiswa: membantu mengelola tugas kuliah, mencatat suasana hati, menulis jurnal, dan **pengingat untuk beristirahat**.
> PetChill adalah prototipe pendamping aktivitas, bukan alat medis dan bukan sistem pengukur burnout.

## Tentang

Banyak aplikasi produktivitas menekankan berapa banyak tugas yang selesai. PetChill mengambil pendekatan yang lebih seimbang: istirahat adalah bagian dari rencana, bukan hadiah. Seekor panda pixel menemani pengguna dan bereaksi sesuai kondisi, misalnya menemani saat menulis jurnal dan mengajak jeda saat fokus sudah terlalu lama.

**Prinsip desain**

- **Anti-hustle culture:** istirahat bukan hadiah yang baru boleh didapat setelah semua tugas selesai.
- **Pengguna memegang kendali:** aplikasi mengingatkan, tidak menghukum dan tidak mengunci fitur apa pun.
- **Self-report, bukan diagnosis:** mood dan durasi fokus dicatat dari input pengguna. Aplikasi tidak mendiagnosis kondisi mental.
- **Privasi:** jurnal disimpan lokal di perangkat dan tidak ikut masuk ke repository.

## Fitur

| Fitur | Keterangan |
|---|---|
| Task Manager | Menambah to do list lalu pet mengurutkan berdasarkan skala prioritas, meringankan beban pengguna agar tugas menumpuk tidak terasa memberatkan |
| Deadline Reminder | Mengingatkan user tentang deadline tugas sesuai yang ditambahkan di task manager dengan kata-kata ala gen-z |
| Mood Check-in | Opsional (Happy, Okay, Tired, Stressed); hanya mengubah teks sapaan, tanpa skor atau diagnosis |
| Journal | Tulis, simpan, tampilkan, dan hapus catatan beserta tanggal dan waktu |
| Focus Tracker | Mulai dan akhiri sesi fokus; total fokus sejak istirahat terakhir dihitung otomatis |
| Rest Reminder | Pengingat lembut saat fokus mencapai ambang (50 menit); pengguna mengonfirmasi sendiri dengan tombol "Saya sudah istirahat" |
| Virtual Pet | Empat state: **Idle**, **Listening** (saat menulis jurnal), **Happy** (tugas baru selesai), **Rest** (ajakan istirahat). Prioritas: Rest > Listening > Happy > Idle |

Batas satu sesi fokus tanpa istirahat adalah 4 jam; setelah itu sesi berhenti otomatis, dan ajakan istirahat tetap tampil sampai pengguna mengonfirmasi.

## Teknologi

- Python 3.12
- [Flet](https://flet.dev) 1.1.2 (antarmuka web)
- Penyimpanan data: file JSON lokal
- Docker dan Docker Compose

## Cara menjalankan

### Prasyarat

- Git
- Docker Desktop atau OrbStack (pastikan sudah berjalan)

### Dengan Docker (disarankan)

```bash
git clone https://github.com/arissanakaharu/PetChill.git
cd PetChill
docker compose up --build
```

Buka `http://localhost:8000` di browser.

| Perintah | Fungsi |
|---|---|
| `docker compose up` | Menjalankan aplikasi (tambahkan `--build` jika `requirements.txt` atau `Dockerfile` berubah) |
| `docker compose restart petchill` | Memulai ulang setelah mengubah kode |
| `docker compose logs -f petchill` | Melihat log aplikasi |
| `docker compose down` | Menghentikan dan menghapus container |

### Tanpa Docker (jalur cadangan)

```bash
python3 -m venv .venv
source .venv/bin/activate        # Windows: .venv\Scripts\activate
pip install -r requirements.txt
python main.py
```

Ikuti alamat atau jendela yang muncul di terminal.

## Menjalankan tes

Logika tiap fitur diuji dengan `unittest` bawaan Python. Dari root repo:

```bash
python3 -m unittest discover -s tests -t . -v
```

Atau lewat Docker:

```bash
docker compose exec petchill python -m unittest discover -s tests -t . -v
```

Hasil yang baik berakhir dengan `OK`.

## Struktur proyek

Setiap fitur punya dua file: `<fitur>.py` berisi logikanya (aturan dan perhitungan), dan `<fitur>_ui.py` berisi tampilannya di Flet. Semua file ada di root repo supaya mudah dibaca dan dijalankan lewat Docker.

```
PetChill/
|-- main.py               # titik masuk: memuat data, membuat dashboard, menjalankan aplikasi
|-- dashboard_ui.py       # merakit layar utama: latar, pet, bubble, kartu fokus, menu dan panel
|
|-- tasks.py              # logika tugas: tambah, selesai, hapus, urutan prioritas
|-- tasks_ui.py           # panel Tugas
|-- mood.py               # logika mood check-in
|-- mood_ui.py            # panel Mood
|-- journal.py            # logika jurnal: tambah, hapus, urutan terbaru
|-- journal_ui.py         # panel Jurnal
|-- focus.py              # logika focus tracker: sesi, total fokus, ambang istirahat
|-- focus_ui.py           # timer fokus dan penghubung ke state pet
|-- pet.py                # logika state pet (Idle, Listening, Happy, Rest) dan nama GIF
|-- pet_ui.py             # pesan bubble dan pemilihan gambar pet
|-- reminder.py           # pengingat istirahat
|-- deadline_reminder.py  # pengingat tenggat tugas
|-- storage.py            # membaca dan menyimpan data JSON
|
|-- assets/               # GIF pet, gambar latar, font
|-- data/                 # file JSON lokal (tidak di-commit)
|-- tests/                # tes unittest untuk logika
|-- Dockerfile
|-- docker-compose.yaml
|-- requirements.txt
|-- .dockerignore
|-- .gitignore
`-- README.md
```

### Alur data

```
tampilan (*_ui.py)  ->  logika (*.py)  ->  storage.py  ->  data/*.json
```

### Aturan yang kami jaga

- **Logika murni:** file logika menerima `data` (dictionary) dan waktu (`now`), lalu mengembalikan `data` yang sudah diperbarui. Tidak ada Flet dan tidak ada baca atau tulis file di dalamnya, sehingga mudah diuji.
- **Satu pintu ke file:** hanya `storage.py` yang menyentuh file JSON.
- **Tampilan tidak menghitung aturan:** file `*_ui.py` hanya memanggil fungsi logika dan menampilkan hasilnya.
- **Prioritas state pet:** Rest, lalu Listening, lalu Happy, lalu Idle (lihat `pet.py`).

Logika tiap fitur dibuat sebagai fungsi murni (menerima `data` dan `now`, mengembalikan `data`), tanpa impor Flet dan tanpa membaca atau menulis file, sehingga mudah diuji.

## Data dan privasi

- Data disimpan sebagai teks biasa di folder `data/` pada perangkat sendiri.
- `data/*.json` masuk `.gitignore` dan `.dockerignore`. Jangan pernah meng-commit jurnal asli.
- Gunakan **data dummy** untuk demo, video, dan pengujian.
- PetChill bukan layanan krisis dan bukan pengganti bantuan profesional.

## Tim

| Nama | Tanggung jawab |
|---|---|
| Hanunnisa Nurzahra Putri Diar (2606748364)| Mengerjakan fitur focus tracker, virtual pet, dan membuat aset gambar panda |
| Lindsay Marzia Budiman (2606748540) | Membuat fitur journal, rest reminder, deadline reminder, dan mengedit video demo |
| Nicholas Raphael Immanuel (2606806061) | Mengerjakan fitur task manager dan mood check-in |
| Bersama | Desain UI/UX dan dokumentasi |

## Alur kerja tim

Setiap fitur dikerjakan di branch sendiri (misalnya `feature/journal`), digabung ke `main` lewat pull request yang direview anggota lain, dan `main` selalu bisa dijalankan.



## Video Demo

https://youtu.be/B0ywmbsbcVQ?si=pAa6Ide2CpPs17al

## Yang sengaja tidak dikerjakan (MVP)

Login dan autentikasi, sinkronisasi cloud, chatbot atau AI therapist, statistik produktivitas yang kompleks, sistem reward atau streak yang membuat pengguna merasa bersalah, dan penguncian fitur saat pet lelah.

## Kredit

- Aset pet: dibuat oleh Hanun, dibantu Sprite AI dan Piskel.
- Antarmuka dibuat dengan [Flet](https://flet.dev).
