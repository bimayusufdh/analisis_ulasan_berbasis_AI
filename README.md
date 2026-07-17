# 🤖 Sistem Analisis Ulasan E-Commerce & Pelaporan Otomatis Berbasis AI

Sistem otomasi *Data Pipeline Enterprise* berbasis **Python** untuk mengekstraksi, menyaring, dan menganalisis ulasan pelanggan secara *real-time* dari platform *e-commerce* (Shopee & TikTok Shop) atau Google Sheets. Hasil analisis sentimen dan kategori keluhan diproses menggunakan LLM (`gpt-5.4-mini` via Premzone API) dan langsung dicatat ke dashboard **Google Sheets** secara otomatis.

---

## 🚀 Fitur Utama

- **Modular Data Ingestion (Routing Source Mode):** Fleksibilitas jalur data yang mendukung 3 mode input dinamis: *Marketplace API*, *Google Sheets Raw Input*, dan *Fallback Simulation*.
- **Deduplication Engine (Manajemen Anti-Duplikasi):** Sistem pemindaian ID ulasan berbasis *Hashing MD5* untuk mendeteksi dan melewati data lama, menjamin kebersihan data sekaligus efisiensi kuota/biaya API.
- **Resilient Network Handling (Tahan Banting):** Implementasi arsitektur *Exponential Backoff dengan Jitter* untuk menangani gangguan jaringan dan *transient errors* (HTTP 429/503) agar skrip tidak mati di tengah jalan.
- **Cost-Efficiency & A/B Tested:** Teruji secara berkala memangkas biaya operasional API hingga 80% dengan performa deteksi komplain yang lebih tajam dibandingkan model kasta di atasnya.

---

## 🛠️ Arsitektur & Tech Stack

- **Core Language:** Python 3.14+
- **AI Engine:** OpenAI Compatible SDK (via API Aggregator Premzone.ai)
- **Model Default:** `gpt-5.4-mini`
- **Integrasi Database:** Google Sheets API (`gspread`, `oauth2client`)
- **Keamanan Sistem:** `python-dotenv` (Enkapsulasi API Key lokal)

---

## 📁 Struktur Direktori Proyek

```
ai_ecommerce_analyzer/
│
├── .venv/                  # Virtual Environment Python
├── kredensial.json         # Token Akses Keamanan Google Cloud Platform (GCP)
├── .env                    # Environment Variables (Rahasia/Lokal)
├── .gitignore              # Daftar file pembatasan upload Git
├── requirements.txt        # Daftar library/dependensi proyek
├── retail_automation.py    # Skrip Engine Utama Otomasi Python
└── README.md               # Dokumentasi Teknis Proyek
```

---

## 📋 Panduan Instalasi & Penggunaan Lokal
# Langkah 1: Pengeklonan Repositori
Buka terminal komputer Anda, lalu unduh repositori ini:

git clone https://github.com/username-anda/ai-ecommerce-analyzer.git
cd ai-ecommerce-analyzer

--

# Langkah 2: Pembuatan Virtual Environment
Buat lingkungan virtual terisolasi agar library tidak bentrok dengan sistem global:

- **Membuat venv baru**
python -m venv .venv

- **Aktivasi venv (Windows PowerShell)**
.\.venv\Scripts\activate

- **Aktivasi venv (Linux/macOS)**
source .venv/bin/activate

--

# Langkah 3: Instalasi Dependensi
Instal seluruh library pendukung yang tercatat di file requirements.txt:

pip install -r requirements.txt

--

# Langkah 4: Konfigurasi File Lingkungan (.env)
Buat file bernama .env di folder utama (root), lalu masukkan API Key Anda:

PREMZONE_API_KEY=pk-xxxxxx-masukkan-api-key-premzone-anda
DATA_SOURCE_MODE=SIMULATION

Catatan: File kredensial.json dari Google Cloud Console juga harus diletakkan di folder yang sama.

--

# Langkah 5: Eksekusi Program
Jalankan perintah berikut untuk memulai pipa data otomatisasi:

python retail_automation.py

---

## 🕒 Otomatisasi Jadwal Server (Production Deployment)

Agar skrip ini berjalan mandiri secara terjadwal tanpa perlu diklik manual, Anda bisa memasang sistem penjadwalan di server VPS tempat proyek ini disimpan:

# A. Menggunakan Linux Server (Cron Job)
Ketik perintah crontab -e pada server Linux Anda, lalu tambahkan baris ini di bagian paling bawah untuk mengeksekusi otomatis setiap hari pukul 23:00 malam:

0 23 * * * /path/ke/proyek/.venv/bin/python /path/ke/proyek/retail_automation.py >> /path/ke/proyek/automation_log.txt 2>&1

# B. Menggunakan Windows Server (Task Scheduler via PowerShell)
Buka PowerShell dengan hak akses Administrator, lalu jalankan perintah berikut:

$Action = New-ScheduledTaskAction -Execute "D:\path\ke\proyek\.venv\Scripts\python.exe" -Argument "retail_automation.py" -WorkingDirectory "D:\path\ke\proyek\"
$Trigger = New-ScheduledTaskTrigger -Daily -At 11:00PM
Register-ScheduledTask -TaskName "QutbyAIReviewAutomation" -Action $Action -Trigger$Trigger -Description "Otomasi Analisis Review AI Harian"

## Kontributor & Pengembang: Bima Yusuf Dharmahita – Gen AI Automation Specialist ##
