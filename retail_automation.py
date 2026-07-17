import os
import hashlib  # Digunakan untuk membuat ID unik dummy jika tidak ada ID dari server
import time
import random
import gspread
from oauth2client.service_account import ServiceAccountCredentials
from openai import OpenAI
from dotenv import load_dotenv

load_dotenv() # Muat variabel dari file .env

print("======= SISTEM OTOMASI AI RETAIL ENTERPRISE DIMULAI =======")

# ==========================================
# 1. KONFIGURASI UTAMA & INTEGRASI API AI (FAIL-FAST)
# ==========================================

# 1. Validasi API Key (Wajib ada!)
PREMZONE_API_KEY = os.getenv("PREMZONE_API_KEY")
if not PREMZONE_API_KEY or len(PREMZONE_API_KEY) < 20:
    raise ValueError(
        "\n[CRITICAL ERROR] 'PREMZONE_API_KEY' tidak ditemukan, kosong, atau terlalu pendek! "
        "\nEksekusi dihentikan untuk mencegah kegagalan sistem dan mengamankan kuota."
    )

# 2. Ambil Mode secara ketat (Tanpa memberikan nilai default 'SIMULATION')
DATA_SOURCE_MODE = os.getenv("DATA_SOURCE_MODE")

# Daftar mode yang diizinkan oleh sistem
VALID_MODES = ['MARKETPLACE_API', 'GOOGLE_SHEETS_INPUT', 'SIMULATION']

# 3. Validasi Mode (Jika kosong atau tidak valid, program langsung CRASH)
if not DATA_SOURCE_MODE:
    raise ValueError(
        "\n[CRITICAL ERROR] 'DATA_SOURCE_MODE' tidak didefinisikan di file .env! "
        "\nProgram sengaja dihentikan untuk mencegah pemborosan token API pada data yang salah."
    )

if DATA_SOURCE_MODE not in VALID_MODES:
    raise ValueError(
        f"\n[CRITICAL ERROR] Mode '{DATA_SOURCE_MODE}' tidak dikenal! "
        f"\nHarap gunakan salah satu mode valid berikut pada file .env Anda: {VALID_MODES}"
    )

# Jika semua validasi lolos, baru inisialisasi client AI
ai_client = OpenAI(
    api_key=PREMZONE_API_KEY,
    base_url="https://api.premzone.co/v1"
)


# ==========================================
# 2. INISIALISASI GOOGLE SHEETS API
# ==========================================
scope = ["https://spreadsheets.google.com/feeds", "https://www.googleapis.com/auth/drive"]
creds = ServiceAccountCredentials.from_json_keyfile_name("kredensial.json", scope)
sheets_client = gspread.authorize(creds)

# Ambil ID Spreadsheet secara aman dari .env
SPREADSHEET_OUTPUT_ID = os.getenv("SPREADSHEET_OUTPUT_ID")
SPREADSHEET_INPUT_ID = os.getenv("SPREADSHEET_INPUT_ID") # ID Spreadsheet sumber data ulasan

# Validasi ID Spreadsheet Output
if not SPREADSHEET_OUTPUT_ID or len(SPREADSHEET_OUTPUT_ID) < 15:
    raise ValueError(
        "\n[CRITICAL ERROR] 'SPREADSHEET_OUTPUT_ID' tidak valid atau tidak ditemukan di file .env! "
        "\nSistem membutuhkan ID file untuk menyimpan dashboard laporan."
    )

# Validasi jika mode input sheet aktif, tapi ID spreadsheet input kosong
if DATA_SOURCE_MODE == 'GOOGLE_SHEETS_INPUT' and (not SPREADSHEET_INPUT_ID or len(SPREADSHEET_INPUT_ID) < 15):
    raise ValueError(
        "\n[CRITICAL ERROR] Mode input Google Sheets aktif, tetapi 'SPREADSHEET_INPUT_ID' kosong atau tidak valid di .env!"
    )

# 1. Buka File Output (Tempat dashboard hasil analisis) menggunakan ID (open_by_key)
try:
    spreadsheet_output = sheets_client.open_by_key(SPREADSHEET_OUTPUT_ID)
    sheet_output = spreadsheet_output.worksheet("Sheet5")
except Exception as e:
    raise SystemError(
        f"\n[CRITICAL ERROR] Gagal membuka file output ID '{SPREADSHEET_OUTPUT_ID}'. "
        f"\nPastikan ID benar dan email Service Account GCP telah diberikan akses EDITOR. Detail: {e}"
    )

# 2. Buka File Input (Hanya jika kita menggunakan mode input Google Sheets) menggunakan ID (open_by_key)
spreadsheet_input = None
if DATA_SOURCE_MODE == 'GOOGLE_SHEETS_INPUT':
    try:
        # Membuka file kedua yang berbeda berdasarkan ID
        spreadsheet_input = sheets_client.open_by_key(SPREADSHEET_INPUT_ID)
        print(f"[- INFO -] Berhasil terhubung ke File Input ID: {SPREADSHEET_INPUT_ID}")
    except Exception as e:
        raise FileNotFoundError(
            f"[CRITICAL ERROR] Gagal membuka file input ID '{SPREADSHEET_INPUT_ID}'. "
            f"\nPastikan ID benar dan email Service Account GCP telah diberikan akses EDITOR. Detail: {e}"
        )


# ==========================================
# 3. FITUR AUTO-HEADER (PEMBUATAN HEADER OTOMATIS)
# ==========================================
headers_target = ['Review ID', 'Tanggal', 'Nama Produk', 'Ulasan', 'Sentimen', 'Kategori', 'Solusi']
try:
    # Ambil baris pertama untuk dianalisis
    first_row = sheet_output.row_values(1)
    
    if not first_row:
        # Jika sheet kosong, langsung tulis header di baris pertama
        sheet_output.insert_row(headers_target, 1)
        print("[- INFO -] Dashboard kosong. Sukses membuat header otomatis pada Baris 1.")
    elif first_row[0] != 'Review ID':
        # Jika sudah ada data tanpa header, sisipkan header di baris 1 (data lama akan bergeser ke bawah)
        sheet_output.insert_row(headers_target, 1)
        print("[- INFO -] Data tanpa header terdeteksi di Baris 1. Menyisipkan header otomatis dan menggeser data ke bawah.")
except Exception as e:
    print(f"[- WARNING -] Gagal memverifikasi/membuat header otomatis: {e}")


# ==========================================
# 4. FITUR KANDIDAT: INTEGRASI API RESMI (NONAKTIF/READY-TO-USE)
# ==========================================
def fetch_from_marketplace_apis():
    print("[- INFO -] Menghubungkan ke API Resmi Shopee & TikTok Shop...")
    data_fetched = []
    return data_fetched


# ==========================================
# 5. FITUR PRODUKSI: INGESTI DATA DARI GOOGLE SHEETS INPUT
# ==========================================
def fetch_from_google_sheets_input():
    try:
        sheet_input = spreadsheet_input.worksheet("raw_input_noID")
        records = sheet_input.get_all_records()
        
        data_cleaned = []
        for row in records:
            unique_str = f"{row['Tanggal']}-{row['Nama Produk']}-{row['Ulasan Pelanggan']}"
            generated_id = hashlib.md5(unique_str.encode('utf-8')).hexdigest()[:10].upper()
            
            data_cleaned.append({
                "review_id": str(row.get('Review ID', '') or generated_id),
                "tanggal": row['Tanggal'],
                "produk": row['Nama Produk'],
                "ulasan": row['Ulasan Pelanggan']
            })
        return data_cleaned
    except Exception as e:
        print(f"❌ Gagal membaca Google Sheets Input: {e}")
        return []


# ==========================================
# 6. DATA SIMULASI LOKAL (FALLBACK MODE)
# ==========================================
ulasan_simulasi = [
    {"review_id": "REV-001", "tanggal": "2026-07-13", "produk": "Kulot Denim Premium", "ulasan": "Bahannya adem banget dan jahitannya rapi, tapi sayang ukurannya agak kekecilan di paha saya. Next mau tukar size."},
    {"review_id": "REV-002", "tanggal": "2026-07-13", "produk": "Kemeja Linen Oversize", "ulasan": "Warna gak sesuai foto! Di foto kelihatannya sage green pas datang malah kayak olive tua. Agak kecewa sih."},
    {"review_id": "REV-003", "tanggal": "2026-07-13", "produk": "Hijab Voal Laser Cut", "ulasan": "Bagus banget!! Bahannya lembut, gampang dibentuk, dan pengirimannya cepat sekali. Langganan deh ini."}
]


# ==========================================
# 7. PENENTUAN SUMBER DATA (ROUTING PIPELINE)
# ==========================================
if DATA_SOURCE_MODE == 'MARKETPLACE_API':
    ulasan_masuk = fetch_from_marketplace_apis()
elif DATA_SOURCE_MODE == 'GOOGLE_SHEETS_INPUT':
    ulasan_masuk = fetch_from_google_sheets_input()
else:
    ulasan_masuk = ulasan_simulasi


# ==========================================
# 8. MANAJEMEN ANTI-DUPLIKASI (DEDUPLICATION SYSTEM)
# ==========================================
try:
    existing_review_ids = sheet_output.col_values(1)
    print(f"[- INFO -] Sistem mendeteksi {len(existing_review_ids) - 1} data ulasan yang sudah pernah dianalisis sebelumnya.\n")
except Exception as e:
    existing_review_ids = []
    print(f"[- WARNING -] Gagal memuat data ID duplikasi: {e}")


# ==========================================
# 9. PROSES CORE ENGINE DENGAN BACKOFF LOGIC
# ==========================================
for index, item in enumerate(ulasan_masuk, start=1):
    current_id = item['review_id']
    
    # CEK DUPLIKASI: Skip jika data sudah ada di dashboard
    if current_id in existing_review_ids:
        print(f"[Data {index}/{len(ulasan_masuk)}] ⏭️ Ulasan dengan ID {current_id} DILEWATI.")
        continue

    print(f"\n[Proses Data {index}/{len(ulasan_masuk)}] Menganalisis produk: {item['produk']} (ID: {current_id})...")
    
    # PROMPT TERBARU: DYNAMIC & CONSISTENT CATEGORIZATION
    prompt_sistem = (
        "Kamu adalah sistem AI Analis Produk di perusahaan fashion Retail. "
        "Tugasmu adalah menganalisis ulasan pelanggan secara objektif dan singkat. "
        "Format jawaban HARUS tepat 3 baris tanpa teks tambahan apa pun, dengan format:\n"
        "Sentimen: [Isi dengan Positif / Negatif / Netral]\n"
        "Kategori: [Gunakan kategori utama jika sesuai (Ukuran / Warna / Bahan / Layanan). "
        "Jika ulasan membahas komponen fisik lain yang tidak ada di daftar dasar tersebut, kamu wajib membuat kategori baru secara dinamis dan konsisten. "
        "Contoh: jika ulasan mengeluhkan tentang 'resleting', 'zipper', 'sleting macet', atau 'resleting seret', kategorikan secara konsisten ke dalam satu nama: 'Resleting'. "
        "Jika mengeluhkan tentang 'jahitan lepas', 'benang keluar', atau 'obras rusak', kategorikan ke dalam: 'Jahitan'. "
        "Jika ulasan bersifat positif secara umum tanpa keluhan spesifik, isi dengan 'Tidak Ada'.]\n"
        "Solusi: [Tindakan singkat yang harus diambil tim Retail untuk meningkatkan pengalaman pelanggan]"
    )
    
    try:
        def generate_with_retry(prompt_sys, prompt_user, model='gpt-5.4-mini', max_retries=5, base_delay=2.0):
            last_exc = None
            for attempt in range(1, max_retries + 1):
                try:
                    return ai_client.chat.completions.create(
                        model=model,
                        messages=[
                            {"role": "system", "content": prompt_sys},
                            {"role": "user", "content": prompt_user}
                        ]
                    )
                except Exception as exc:
                    last_exc = exc
                    msg = str(exc)
                    transient = ('503' in msg) or ('429' in msg) or ('rate limit' in msg.lower())
                    if not transient:
                        raise
                    wait = (base_delay ** attempt) + random.random()
                    print(f"- Terjadi kendala antrean (attempt {attempt}/{max_retries}). Menunggu {wait:.1f}s sebelum retry...")
                    time.sleep(wait)
            raise last_exc

        response = generate_with_retry(prompt_sistem, item['ulasan'])
        hasil_teks = response.choices[0].message.content
        hasil_ai = hasil_teks.strip().split("\n")
        
        sentimen = hasil_ai[0].replace("Sentimen:", "").strip()
        kategori = hasil_ai[1].replace("Kategori:", "").strip()
        solusi = hasil_ai[2].replace("Solusi:", "").strip()
        
        # SUNTIK DATA BARU KE GOOGLE SHEETS
        baris_baru = [
            current_id,         # Kolom A (Kunci Utama untuk Anti-Duplikasi)
            item['tanggal'],    # Kolom B
            item['produk'],     # Kolom C
            item['ulasan'],     # Kolom D
            sentimen,           # Kolom E
            kategori,           # Kolom F
            solusi              # Kolom G
        ]
        sheet_output.append_row(baris_baru)
        print(f"✔️ Berhasil mencatat insight produk '{item['produk']}' ke Google Sheets.")
        
        time.sleep(2)
        
    except Exception as e:
        print(f"❌ Gagal memproses data ke-{index}. Error: {e}")

print("\n======= PROSES OTOMASI SELESAI =======")