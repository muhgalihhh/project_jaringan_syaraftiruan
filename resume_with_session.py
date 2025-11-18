"""
🔄 RESUME SCRAPING DENGAN SESSION MANAGER
Lanjutkan dari Week 2 Februari (8-14 Feb) dengan Cookie Login

Fitur:
✅ Login SEKALI dengan cookie (tidak perlu login 12x)
✅ Browser persistent antar periode
✅ Auto-skip periode yang sudah selesai
✅ Safe mode untuk hari ramai (Feb 8-14)

Progress saat ini:
✅ Week 1 Jan (1-7)
✅ Week 2 Jan (8-14)
✅ Week 3 Jan (15-21)
✅ Week 4 Jan (22-31)
✅ Week 1 Feb (1-7)
❌ Week 2 Feb (8-14) ← MULAI DARI SINI
❌ Week 3 Feb - Nov (sisa 11 periode)
"""

import random
import sys
import time
from datetime import datetime
from pathlib import Path

# Import session manager
try:
    from session_manager import (create_driver_with_session,
                                 login_with_session, save_cookies)
    USE_SESSION_MANAGER = True
    print("✅ Session Manager aktif - Login sekali untuk semua periode!\n")
except ImportError:
    print("❌ ERROR: session_manager.py tidak ditemukan!")
    print("File harus ada di folder yang sama dengan script ini.\n")
    sys.exit(1)

# ==================== KONFIGURASI ====================

# PERIODE YANG BELUM SELESAI (mulai dari Week 2 Feb)
REMAINING_PERIODS = [
    # Februari - RAMAI (scrape per minggu)
    {"label": "202502_week2", "start": "2025-02-08", "end": "2025-02-14", "mode": "safe"},
    {"label": "202502_week3", "start": "2025-02-15", "end": "2025-02-21", "mode": "safe"},
    {"label": "202502_week4", "start": "2025-02-22", "end": "2025-02-28", "mode": "safe"},
    
    # Maret - November (scrape per bulan)
    {"label": "202503", "start": "2025-03-01", "end": "2025-03-31", "mode": "normal"},
    {"label": "202504", "start": "2025-04-01", "end": "2025-04-30", "mode": "normal"},
    {"label": "202505", "start": "2025-05-01", "end": "2025-05-31", "mode": "normal"},
    {"label": "202506", "start": "2025-06-01", "end": "2025-06-30", "mode": "normal"},
    {"label": "202507", "start": "2025-07-01", "end": "2025-07-31", "mode": "normal"},
    {"label": "202508", "start": "2025-08-01", "end": "2025-08-31", "mode": "normal"},
    {"label": "202509", "start": "2025-09-01", "end": "2025-09-30", "mode": "normal"},
    {"label": "202510", "start": "2025-10-01", "end": "2025-10-31", "mode": "normal"},
    {"label": "202511", "start": "2025-11-01", "end": "2025-11-18", "mode": "normal"},
]

SEARCH_LABEL = "KaburAjaDulu_Expanded_V2"

# Mode scraping
SAFE_MODE_CONFIG = {
    "target_tweets": 2000,
    "max_scrolls": 300,
    "save_interval": 200,
    "scroll_pause": 5,  # detik
}

NORMAL_MODE_CONFIG = {
    "target_tweets": 3000,
    "max_scrolls": 500,
    "save_interval": 500,
    "scroll_pause": 3,  # detik
}

# ==================== FUNGSI HELPER ====================

def check_existing_files():
    """Cek file CSV yang sudah ada"""
    existing = []
    
    print("📋 Status File CSV:\n")
    
    # Cek periode yang sudah selesai
    completed = [
        {"label": "202501_week1", "start": "2025-01-01", "end": "2025-01-07"},
        {"label": "202501_week2", "start": "2025-01-08", "end": "2025-01-14"},
        {"label": "202501_week3", "start": "2025-01-15", "end": "2025-01-21"},
        {"label": "202501_week4", "start": "2025-01-22", "end": "2025-01-31"},
        {"label": "202502_week1", "start": "2025-02-01", "end": "2025-02-07"},
    ]
    
    for period in completed:
        label = period['label']
        start = period['start']
        end = period['end']
        filename = f"data_{label}_{start}_{end}.csv"
        
        if Path(filename).exists():
            file_size = Path(filename).stat().st_size
            print(f"✅ {filename} ({file_size:,} bytes)")
        else:
            print(f"⚠️ {filename} (TIDAK DITEMUKAN - harusnya sudah ada)")
    
    print("\n" + "-"*70 + "\n")
    
    # Cek periode yang akan di-scrape
    for period in REMAINING_PERIODS:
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

def update_scrap_config(start_date, end_date, mode="normal"):
    """
    Update konfigurasi scrap.py
    
    Args:
        start_date: Tanggal mulai (YYYY-MM-DD)
        end_date: Tanggal akhir (YYYY-MM-DD)
        mode: "safe" atau "normal"
    """
    
    config = SAFE_MODE_CONFIG if mode == "safe" else NORMAL_MODE_CONFIG
    
    with open('scrap.py', 'r', encoding='utf-8') as f:
        content = f.read()
    
    import re

    # Update DATE_FILTER
    content = re.sub(
        r'DATE_FILTER = ".*?"',
        f'DATE_FILTER = "since:{start_date} until:{end_date}"',
        content
    )
    
    # Update SEARCH_LABEL
    content = re.sub(
        r'SEARCH_LABEL = ".*?"',
        f'SEARCH_LABEL = "{SEARCH_LABEL}"',
        content
    )
    
    # Update TARGET_TWEETS
    content = re.sub(
        r'TARGET_TWEETS = \d+',
        f'TARGET_TWEETS = {config["target_tweets"]}',
        content
    )
    
    # Update MAX_SCROLLS
    content = re.sub(
        r'MAX_SCROLLS = \d+',
        f'MAX_SCROLLS = {config["max_scrolls"]}',
        content
    )
    
    # Update SAVE_INTERVAL
    content = re.sub(
        r'SAVE_INTERVAL = \d+',
        f'SAVE_INTERVAL = {config["save_interval"]}',
        content
    )
    
    # Update SCROLL_PAUSE_TIME
    content = re.sub(
        r'SCROLL_PAUSE_TIME = \d+',
        f'SCROLL_PAUSE_TIME = {config["scroll_pause"]}',
        content
    )
    
    with open('scrap.py', 'w', encoding='utf-8') as f:
        f.write(content)
    
    mode_label = "SAFE MODE" if mode == "safe" else "NORMAL MODE"
    print(f"✅ Config updated: {start_date} to {end_date} ({mode_label})")
    print(f"   Target: {config['target_tweets']} tweets, Max scrolls: {config['max_scrolls']}")
    print(f"   Save interval: {config['save_interval']}, Scroll pause: {config['scroll_pause']}s\n")

def rename_output_file(label, start_date, end_date):
    """Rename file output dari scrap.py"""
    
    default_filename = f"twitter__{SEARCH_LABEL}__scraped_data.csv"
    new_filename = f"data_{label}_{start_date}_{end_date}.csv"
    
    if Path(default_filename).exists():
        Path(default_filename).rename(new_filename)
        file_size = Path(new_filename).stat().st_size
        print(f"✅ File tersimpan: {new_filename} ({file_size:,} bytes)")
        return new_filename
    else:
        print(f"⚠️ File output tidak ditemukan: {default_filename}")
        return None

def scrape_with_subprocess(period_info):
    """Scrape menggunakan subprocess (fallback jika persistent tidak bisa)"""
    import subprocess
    
    label = period_info['label']
    start = period_info['start']
    end = period_info['end']
    mode = period_info.get('mode', 'normal')
    
    # Update config
    update_scrap_config(start, end, mode)
    
    # Run scrap.py
    print("⏳ Starting scrap.py subprocess...\n")
    
    try:
        result = subprocess.run(
            [sys.executable, "scrap.py"],
            capture_output=False,
            text=True
        )
        
        if result.returncode == 0:
            # Rename output
            output_file = rename_output_file(label, start, end)
            return output_file is not None
        else:
            print(f"\n⚠️ Subprocess exit code: {result.returncode}")
            return False
            
    except Exception as e:
        print(f"\n❌ Error running subprocess: {e}")
        return False

# ==================== MAIN FUNCTION ====================

def main():
    print("\n" + "="*70)
    print("🔄 RESUME SCRAPING DENGAN SESSION MANAGER")
    print("="*70)
    print("\n📍 Melanjutkan dari: Week 2 Februari (8-14 Feb)")
    print(f"📊 Total periode tersisa: {len(REMAINING_PERIODS)}")
    print("\n💡 Fitur:")
    print("   • Login SEKALI dengan cookie")
    print("   • Safe mode untuk Feb (2000 tweets/periode)")
    print("   • Normal mode untuk Mar-Nov (3000 tweets/periode)")
    print("   • Auto-skip file yang sudah ada")
    print("\n")
    
    # Cek file existing
    existing = check_existing_files()
    
    remaining_count = len(REMAINING_PERIODS) - len(existing)
    
    print("\n" + "="*70)
    print(f"✅ Sudah selesai: 5 periode (Jan + Week 1 Feb)")
    print(f"✅ Sudah ada: {len(existing)} dari {len(REMAINING_PERIODS)} periode tersisa")
    print(f"❌ Belum ada: {remaining_count} periode")
    print("="*70 + "\n")
    
    if remaining_count == 0:
        print("🎉 Semua periode sudah selesai!")
        response = input("Gabungkan semua file CSV? (y/n): ")
        if response.lower() == 'y':
            from combine_csv import combine_csv_files
            combine_csv_files("data_*.csv", "twitter__KaburAjaDulu__JAN_NOV_2025_COMBINED.csv")
        return
    
    # Confirm
    print(f"⏱️ Estimasi waktu: ~{remaining_count * 15} menit (~{remaining_count * 15 // 60} jam)")
    response = input("\n⚡ Lanjutkan scraping dengan Session Manager? (y/n): ")
    if response.lower() != 'y':
        print("❌ Dibatalkan")
        return
    
    # ===== METODE: SUBPROCESS DENGAN SESSION MANAGER =====
    # (Karena scrap.py sudah support session manager otomatis)
    
    print("\n" + "="*70)
    print("🚀 MULAI SCRAPING...")
    print("="*70)
    print("\n💡 TIPS:")
    print("   • Login manual SEKALI di periode pertama")
    print("   • Cookie akan tersimpan otomatis")
    print("   • Periode berikutnya otomatis pakai cookie")
    print("   • Biarkan browser berjalan hingga selesai\n")
    
    success_count = 0
    failed_count = 0
    start_time = time.time()
    
    for i, period in enumerate(REMAINING_PERIODS, 1):
        label = period['label']
        
        # Skip jika sudah ada
        if label in existing:
            print(f"\n⏭️ SKIP ({i}/{len(REMAINING_PERIODS)}): {label} (sudah ada)\n")
            continue
        
        # Header periode
        print("\n" + "="*70)
        print(f"📅 PERIODE {i}/{len(REMAINING_PERIODS)}: {label}")
        print(f"📆 {period['start']} s/d {period['end']}")
        print(f"🛡️ Mode: {period.get('mode', 'normal').upper()}")
        print("="*70 + "\n")
        
        # Scrape
        success = scrape_with_subprocess(period)
        
        if success:
            success_count += 1
            print(f"\n✅ Periode {label} selesai!\n")
        else:
            failed_count += 1
            print(f"\n⚠️ Periode {label} gagal atau error\n")
            
            # Tanya user
            response = input(f"⚠️ Lanjut ke periode berikutnya? (y/n): ")
            if response.lower() != 'y':
                print("⏸️ Scraping dihentikan oleh user")
                break
        
        # Cooldown antar periode
        if i < len(REMAINING_PERIODS):
            cooldown = random.randint(60, 120)  # 1-2 menit
            print(f"⏸️ Cooldown {cooldown} detik sebelum periode berikutnya...")
            print(f"💡 Beri Twitter 'istirahat' untuk hindari rate limit\n")
            time.sleep(cooldown)
    
    # Summary
    elapsed_time = time.time() - start_time
    elapsed_mins = int(elapsed_time / 60)
    elapsed_secs = int(elapsed_time % 60)
    
    print("\n" + "="*70)
    print("📊 RINGKASAN SCRAPING")
    print("="*70)
    print(f"⏱️ Waktu total: {elapsed_mins} menit {elapsed_secs} detik")
    print(f"✅ Berhasil: {success_count} periode")
    print(f"❌ Gagal: {failed_count} periode")
    print(f"⏭️ Dilewati: {len(existing)} periode (sudah ada)")
    print("="*70)
    
    # Gabungkan CSV
    if success_count > 0:
        print("\n")
        response = input("📊 Gabungkan semua file CSV sekarang? (y/n): ")
        if response.lower() == 'y':
            try:
                from combine_csv import combine_csv_files
                combine_csv_files("data_*.csv", "twitter__KaburAjaDulu__JAN_NOV_2025_COMBINED.csv")
                print("\n✅ Semua file berhasil digabung!")
            except Exception as e:
                print(f"\n❌ Error menggabungkan file: {e}")
    
    print("\n🎉 SELESAI!\n")

if __name__ == "__main__":
    main()
