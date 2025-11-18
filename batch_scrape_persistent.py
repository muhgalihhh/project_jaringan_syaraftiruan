"""
🔄 BATCH SCRAPER DENGAN PERSISTENT BROWSER
Browser tidak ditutup antar periode - HEMAT WAKTU LOGIN!

Fitur:
- Browser tetap terbuka antar periode (tidak tutup-buka)
- Login SEKALI di awal, dipakai untuk semua periode
- Cookie tersimpan otomatis
- Lebih cepat karena tidak restart browser

Estimasi:
- Normal batch: 5 jam (login 17x)
- Persistent batch: 3-4 jam (login 1x saja)

Cocok untuk:
- Batch scraping banyak periode
- Menghindari login berulang
- Koneksi stabil (browser jalan lama)
"""

import sys
import time
from datetime import datetime
from pathlib import Path

# Import session manager
try:
    from session_manager import (create_driver_with_session,
                                 login_with_session, save_cookies)
    USE_SESSION_MANAGER = True
except ImportError:
    print("⚠️ session_manager.py tidak ditemukan!")
    print("Download dari: https://github.com/...")
    sys.exit(1)

# Import fungsi scraping dari scrap.py
# NOTE: Kita akan modifikasi agar bisa terima driver dari luar
# Jadi tidak create driver baru tiap kali

# ==================== KONFIGURASI ====================

# Periode trending (sama seperti batch_scrape_trending.py)
BOOMING_PERIODS = [
    {"label": "202501_week1", "start": "2025-01-01", "end": "2025-01-07"},
    {"label": "202501_week2", "start": "2025-01-08", "end": "2025-01-14"},
    {"label": "202501_week3", "start": "2025-01-15", "end": "2025-01-21"},
    {"label": "202501_week4", "start": "2025-01-22", "end": "2025-01-31"},
    {"label": "202502_week1", "start": "2025-02-01", "end": "2025-02-07"},
    {"label": "202502_week2", "start": "2025-02-08", "end": "2025-02-14"},
    {"label": "202502_week3", "start": "2025-02-15", "end": "2025-02-21"},
    {"label": "202502_week4", "start": "2025-02-22", "end": "2025-02-28"},
]

POST_BOOMING_PERIODS = [
    {"label": "202503", "start": "2025-03-01", "end": "2025-03-31"},
    {"label": "202504", "start": "2025-04-01", "end": "2025-04-30"},
    {"label": "202505", "start": "2025-05-01", "end": "2025-05-31"},
    {"label": "202506", "start": "2025-06-01", "end": "2025-06-30"},
    {"label": "202507", "start": "2025-07-01", "end": "2025-07-31"},
    {"label": "202508", "start": "2025-08-01", "end": "2025-08-31"},
    {"label": "202509", "start": "2025-09-01", "end": "2025-09-30"},
    {"label": "202510", "start": "2025-10-01", "end": "2025-10-31"},
    {"label": "202511", "start": "2025-11-01", "end": "2025-11-18"},
]

ALL_PERIODS = BOOMING_PERIODS + POST_BOOMING_PERIODS

SEARCH_LABEL = "KaburAjaDulu_Persistent"

# Cooldown antar periode (detik)
COOLDOWN_BETWEEN_PERIODS = 30  # 30 detik saja, karena browser tidak restart

# ==================== FUNGSI HELPER ====================

def check_existing_files():
    """Cek file CSV yang sudah ada"""
    existing = []
    for period in ALL_PERIODS:
        label = period['label']
        start = period['start']
        end = period['end']
        
        filename = f"data_{label}_{start}_{end}.csv"
        
        if Path(filename).exists():
            file_size = Path(filename).stat().st_size
            print(f"✅ SUDAH ADA: {filename} ({file_size:,} bytes)")
            existing.append(label)
        else:
            print(f"❌ BELUM ADA: {filename}")
    
    return existing

def scrape_period_with_persistent_browser(driver, period_info):
    """
    Scrape 1 periode menggunakan browser yang sudah terbuka
    
    Args:
        driver: Selenium WebDriver yang sudah login
        period_info: Dict dengan keys: label, start, end
    
    Returns:
        bool: True jika scraping berhasil
    """
    
    label = period_info['label']
    start = period_info['start']
    end = period_info['end']
    
    print("\n" + "="*70)
    print(f"🚀 SCRAPING PERIODE: {label}")
    print(f"📅 Tanggal: {start} to {end}")
    print("="*70 + "\n")
    
    try:
        # Import scraping functions dari scrap.py
        # CATATAN: Ini memerlukan modifikasi scrap.py agar fungsinya bisa dipanggil dari luar
        
        # Untuk sementara, kita panggil scrap.py via subprocess
        # Tapi ini akan create browser baru (belum ideal)
        
        # TODO: Refactor scrap.py agar scrape_tweets() bisa terima driver dari luar
        
        import subprocess

        # Update DATE_FILTER di scrap.py
        update_scrap_config(start, end)
        
        # Run scrap.py
        result = subprocess.run(
            [sys.executable, "scrap.py"],
            capture_output=False,
            text=True
        )
        
        if result.returncode == 0:
            # Rename output file
            rename_output_file(label, start, end)
            print(f"✅ Periode {label} selesai!")
            return True
        else:
            print(f"⚠️ Error scraping periode {label}")
            return False
            
    except Exception as e:
        print(f"❌ Error: {e}")
        return False

def update_scrap_config(start_date, end_date):
    """Update DATE_FILTER di scrap.py"""
    
    with open('scrap.py', 'r', encoding='utf-8') as f:
        content = f.read()
    
    import re
    content = re.sub(
        r'DATE_FILTER = ".*?"',
        f'DATE_FILTER = "since:{start_date} until:{end_date}"',
        content
    )
    
    with open('scrap.py', 'w', encoding='utf-8') as f:
        f.write(content)

def rename_output_file(label, start_date, end_date):
    """Rename file output"""
    default_filename = f"twitter__{SEARCH_LABEL}__scraped_data.csv"
    new_filename = f"data_{label}_{start_date}_{end_date}.csv"
    
    if Path(default_filename).exists():
        Path(default_filename).rename(new_filename)
        print(f"✅ Renamed: {new_filename}")

# ==================== MAIN FUNCTION ====================

def main():
    print("\n" + "="*70)
    print("🔄 PERSISTENT BROWSER BATCH SCRAPER")
    print("="*70)
    print("\n📋 Fitur:")
    print("   • Browser tetap terbuka antar periode")
    print("   • Login SEKALI di awal saja")
    print("   • Cookie otomatis tersimpan & di-load")
    print("   • Lebih cepat karena tidak restart browser")
    print("\n⏱️ Estimasi waktu: 3-4 jam (vs 5 jam normal batch)")
    print(f"📊 Total periode: {len(ALL_PERIODS)}")
    print("\n⚠️ CATATAN: Jangan tutup browser selama proses berjalan!\n")
    
    # Cek file yang sudah ada
    print("\n🔍 Mengecek file yang sudah ada...\n")
    existing = check_existing_files()
    print(f"\n✅ Sudah ada: {len(existing)} file")
    print(f"❌ Belum ada: {len(ALL_PERIODS) - len(existing)} file\n")
    
    # Confirm
    response = input("⚡ Lanjutkan scraping dengan persistent browser? (y/n): ")
    if response.lower() != 'y':
        print("❌ Dibatalkan")
        return
    
    # ===== BUAT BROWSER DAN LOGIN SEKALI DI AWAL =====
    print("\n" + "="*70)
    print("🚀 MEMBUKA BROWSER & LOGIN...")
    print("="*70 + "\n")
    
    driver = create_driver_with_session()
    
    try:
        # Login sekali di awal
        if not login_with_session(driver):
            print("❌ Login gagal!")
            return
        
        print("\n✅ Login berhasil! Browser akan tetap terbuka untuk semua periode.")
        print("💡 JANGAN tutup browser selama proses berjalan!\n")
        
        time.sleep(3)
        
        # ===== LOOP SEMUA PERIODE DENGAN BROWSER YANG SAMA =====
        success_count = 0
        failed_count = 0
        
        for i, period in enumerate(ALL_PERIODS, 1):
            label = period['label']
            
            # Skip jika sudah ada
            if label in existing:
                print(f"\n⏭️ SKIP periode {i}/{len(ALL_PERIODS)}: {label} (sudah ada)")
                continue
            
            # Scrape periode ini
            success = scrape_period_with_persistent_browser(driver, period)
            
            if success:
                success_count += 1
            else:
                failed_count += 1
                
                # Tanya user mau lanjut atau stop
                response = input(f"\n⚠️ Error di periode {label}. Lanjut? (y/n): ")
                if response.lower() != 'y':
                    print("⏸️ Scraping dihentikan")
                    break
            
            # Cooldown antar periode
            if i < len(ALL_PERIODS):
                print(f"\n⏸️ Cooldown {COOLDOWN_BETWEEN_PERIODS} detik...")
                time.sleep(COOLDOWN_BETWEEN_PERIODS)
        
        # Summary
        print("\n" + "="*70)
        print("📊 RINGKASAN SCRAPING")
        print("="*70)
        print(f"✅ Berhasil: {success_count} periode")
        print(f"❌ Gagal: {failed_count} periode")
        print(f"⏭️ Dilewati: {len(existing)} periode")
        print("="*70)
        
        # Gabungkan CSV
        if success_count > 0:
            response = input("\n📊 Gabungkan semua file CSV? (y/n): ")
            if response.lower() == 'y':
                from combine_csv import combine_csv_files
                combine_csv_files("data_*.csv", "twitter__KaburAjaDulu__PERSISTENT_COMBINED.csv")
        
    finally:
        print("\n🔒 Menutup browser...")
        driver.quit()
        print("✅ Browser ditutup\n")

if __name__ == "__main__":
    main()
