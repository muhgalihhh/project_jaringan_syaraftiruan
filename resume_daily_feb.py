"""
🛡️ RESUME SCRAPING - PER HARI untuk Periode Ramai
Khusus untuk Week 2-4 Februari (8-28 Feb) yang ramai

Strategi:
- Februari Week 2-4: Scrape PER HARI (bukan per minggu)
- Maret-November: Tetap per bulan
- Login SEKALI dengan session manager
- Safe mode untuk semua hari di Februari

Progress:
✅ Jan Week 1-4 (selesai)
✅ Feb Week 1 (selesai)
✅ Feb 8-13 (sebagian selesai) ← Kena rate limit di tgl 13
❌ Feb 14 ← MULAI DARI SINI
❌ Feb 15-28 (per hari)
❌ Mar-Nov (per bulan)
"""

import random
import sys
import time
from datetime import datetime, timedelta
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

# FEBRUARI - SCRAPE PER HARI (karena ramai!)
FEB_DAILY_PERIODS = [
    # Week 2 Feb (8-14) - SPLIT PER HARI
    {"label": "202502_day08", "start": "2025-02-08", "end": "2025-02-08", "mode": "safe"},
    {"label": "202502_day09", "start": "2025-02-09", "end": "2025-02-09", "mode": "safe"},
    {"label": "202502_day10", "start": "2025-02-10", "end": "2025-02-10", "mode": "safe"},
    {"label": "202502_day11", "start": "2025-02-11", "end": "2025-02-11", "mode": "safe"},
    {"label": "202502_day12", "start": "2025-02-12", "end": "2025-02-12", "mode": "safe"},
    {"label": "202502_day13", "start": "2025-02-13", "end": "2025-02-13", "mode": "safe"},
    {"label": "202502_day14", "start": "2025-02-14", "end": "2025-02-14", "mode": "safe"},  # Valentine!
    
    # Week 3 Feb (15-21) - SPLIT PER HARI
    {"label": "202502_day15", "start": "2025-02-15", "end": "2025-02-15", "mode": "safe"},
    {"label": "202502_day16", "start": "2025-02-16", "end": "2025-02-16", "mode": "safe"},
    {"label": "202502_day17", "start": "2025-02-17", "end": "2025-02-17", "mode": "safe"},
    {"label": "202502_day18", "start": "2025-02-18", "end": "2025-02-18", "mode": "safe"},
    {"label": "202502_day19", "start": "2025-02-19", "end": "2025-02-19", "mode": "safe"},
    {"label": "202502_day20", "start": "2025-02-20", "end": "2025-02-20", "mode": "safe"},
    {"label": "202502_day21", "start": "2025-02-21", "end": "2025-02-21", "mode": "safe"},
    
    # Week 4 Feb (22-28) - SPLIT PER HARI
    {"label": "202502_day22", "start": "2025-02-22", "end": "2025-02-22", "mode": "safe"},
    {"label": "202502_day23", "start": "2025-02-23", "end": "2025-02-23", "mode": "safe"},
    {"label": "202502_day24", "start": "2025-02-24", "end": "2025-02-24", "mode": "safe"},
    {"label": "202502_day25", "start": "2025-02-25", "end": "2025-02-25", "mode": "safe"},
    {"label": "202502_day26", "start": "2025-02-26", "end": "2025-02-26", "mode": "safe"},
    {"label": "202502_day27", "start": "2025-02-27", "end": "2025-02-27", "mode": "safe"},
    {"label": "202502_day28", "start": "2025-02-28", "end": "2025-02-28", "mode": "safe"},
]

# MARET - NOVEMBER - Per Bulan (seperti biasa)
MONTHLY_PERIODS = [
    {"label": "202503 part 2", "start": "2025-03-1", "end": "2025-03-25", "mode": "normal"},
    {"label": "202504", "start": "2025-04-01", "end": "2025-04-30", "mode": "normal"},
    {"label": "202505", "start": "2025-05-01", "end": "2025-05-31", "mode": "normal"},
    {"label": "202506", "start": "2025-06-01", "end": "2025-06-30", "mode": "normal"},
    {"label": "202507", "start": "2025-07-01", "end": "2025-07-31", "mode": "normal"},
    {"label": "202508", "start": "2025-08-01", "end": "2025-08-31", "mode": "normal"},
    {"label": "202509", "start": "2025-09-01", "end": "2025-09-30", "mode": "normal"},
    {"label": "202510", "start": "2025-10-01", "end": "2025-10-31", "mode": "normal"},
    {"label": "202511", "start": "2025-11-01", "end": "2025-11-18", "mode": "normal"},
]

# Gabungkan semua periode
ALL_PERIODS = FEB_DAILY_PERIODS + MONTHLY_PERIODS

SEARCH_LABEL = "KaburAjaDulu_Expanded_V2"

# ==================== MODE KONFIGURASI ====================

# SAFE MODE untuk hari ramai (Feb)
SAFE_MODE_CONFIG = {
    "target_tweets": 1500,      # Lebih rendah untuk 1 hari
    "max_scrolls": 200,         # Batasi scroll
    "save_interval": 150,       # Save lebih sering
    "scroll_pause": 3,          # Detik per scroll
}

# NORMAL MODE untuk bulan biasa (Mar-Nov)
NORMAL_MODE_CONFIG = {
    "target_tweets": 3000,
    "max_scrolls": 500,
    "save_interval": 500,
    "scroll_pause": 3,
}

# ==================== FUNGSI HELPER ====================

def check_existing_files():
    """Cek file CSV yang sudah ada"""
    existing = []
    
    print("📋 Status File CSV:\n")
    
    # Cek periode yang sudah selesai (Januari)
    jan_periods = [
        {"label": "202501_week1", "start": "2025-01-01", "end": "2025-01-07"},
        {"label": "202501_week2", "start": "2025-01-08", "end": "2025-01-14"},
        {"label": "202501_week3", "start": "2025-01-15", "end": "2025-01-21"},
        {"label": "202501_week4", "start": "2025-01-22", "end": "2025-01-31"},
        {"label": "202502_week1", "start": "2025-02-01", "end": "2025-02-07"},
    ]
    
    print("✅ PERIODE SELESAI (Januari + Week 1 Feb):")
    for period in jan_periods:
        label = period['label']
        start = period['start']
        end = period['end']
        filename = f"data_{label}_{start}_{end}.csv"
        
        if Path(filename).exists():
            file_size = Path(filename).stat().st_size
            print(f"   {filename} ({file_size:,} bytes)")
    
    # Cek file Week 2 Feb yang mungkin ada (scraping sebelumnya yang error)
    old_feb_week2 = "data_202502_week2_2025-02-08_2025-02-14.csv"
    if Path(old_feb_week2).exists():
        file_size = Path(old_feb_week2).stat().st_size
        print(f"\n⚠️  FILE LAMA DITEMUKAN:")
        print(f"   {old_feb_week2} ({file_size:,} bytes)")
        print(f"   → File ini berisi data Feb 8-13 (kena rate limit)")
        print(f"   → Data valid, tapi tidak akan dipakai (akan scrape per hari)")
    
    print("\n" + "-"*70 + "\n")
    
    # Cek periode yang akan di-scrape
    print("📊 PERIODE YANG AKAN DI-SCRAPE:\n")
    
    feb_count = 0
    for period in ALL_PERIODS:
        label = period['label']
        start = period['start']
        end = period['end']
        filename = f"data_{label}_{start}_{end}.csv"
        
        if Path(filename).exists():
            file_size = Path(filename).stat().st_size
            print(f"✅ SUDAH ADA: {filename} ({file_size:,} bytes)")
            existing.append(label)
            if label.startswith("202502"):
                feb_count += 1
        else:
            mode_label = "SAFE" if period['mode'] == 'safe' else "NORMAL"
            print(f"❌ BELUM ADA: {filename} ({mode_label} mode)")
    
    return existing, feb_count

def update_scrap_config(start_date, end_date, mode="normal"):
    """Update konfigurasi scrap.py"""
    
    config = SAFE_MODE_CONFIG if mode == "safe" else NORMAL_MODE_CONFIG
    
    with open('scrap.py', 'r', encoding='utf-8') as f:
        content = f.read()
    
    import re
    from datetime import datetime, timedelta

    # PERBAIKAN: Jika scraping 1 hari (start == end), until harus +1 hari
    # Karena Twitter until bersifat eksklusif (tidak termasuk hari tersebut)
    if start_date == end_date:
        # Parse tanggal dan tambah 1 hari
        date_obj = datetime.strptime(end_date, "%Y-%m-%d")
        next_day = date_obj + timedelta(days=1)
        end_date_filter = next_day.strftime("%Y-%m-%d")
    else:
        # Untuk range multi-hari, tetap gunakan end_date asli
        end_date_filter = end_date

    # Update DATE_FILTER
    content = re.sub(
        r'DATE_FILTER = ".*?"',
        f'DATE_FILTER = "since:{start_date} until:{end_date_filter}"',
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
    
    # Display info
    if start_date == end_date:
        date_label = f"{start_date} (until: {end_date_filter})"
    else:
        date_label = f"{start_date} to {end_date}"
    
    print(f"✅ Config: {date_label} ({mode_label})")
    print(f"   Target: {config['target_tweets']} tweets, Scroll: {config['max_scrolls']}, Save: {config['save_interval']}\n")

def rename_output_file(label, start_date, end_date):
    """Rename file output dari scrap.py"""
    
    default_filename = f"twitter__{SEARCH_LABEL}__scraped_data.csv"
    new_filename = f"data_{label}_{start_date}_{end_date}.csv"
    
    if Path(default_filename).exists():
        Path(default_filename).rename(new_filename)
        file_size = Path(new_filename).stat().st_size
        print(f"✅ Tersimpan: {new_filename} ({file_size:,} bytes)")
        return new_filename
    else:
        print(f"⚠️ File output tidak ditemukan: {default_filename}")
        return None

def scrape_with_subprocess(period_info):
    """Scrape menggunakan subprocess"""
    import subprocess
    
    label = period_info['label']
    start = period_info['start']
    end = period_info['end']
    mode = period_info.get('mode', 'normal')
    
    # Update config
    update_scrap_config(start, end, mode)
    
    # Run scrap.py
    print("⏳ Running scrap.py...\n")
    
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
            print(f"\n⚠️ Exit code: {result.returncode}")
            return False
            
    except Exception as e:
        print(f"\n❌ Error: {e}")
        return False

# ==================== MAIN FUNCTION ====================

def main():
    print("\n" + "="*70)
    print("🛡️ RESUME SCRAPING - PER HARI untuk Februari (Anti Rate-Limit)")
    print("="*70)
    print("\n📍 Strategi:")
    print("   • Februari 8-28: Scrape PER HARI (21 hari)")
    print("   • Maret-November: Scrape per bulan (9 bulan)")
    print("   • Safe mode untuk semua hari Februari")
    print("   • Login SEKALI dengan session manager")
    print(f"\n📊 Total periode: {len(ALL_PERIODS)} (21 hari + 9 bulan)")
    print("\n")
    
    # Cek file existing
    existing, feb_count = check_existing_files()
    
    remaining_count = len(ALL_PERIODS) - len(existing)
    feb_remaining = len(FEB_DAILY_PERIODS) - feb_count
    
    print("\n" + "="*70)
    print("📊 RINGKASAN:")
    print("="*70)
    print(f"✅ Januari + Week 1 Feb: 5 periode (selesai)")
    print(f"✅ Februari per hari: {feb_count}/{len(FEB_DAILY_PERIODS)} hari")
    print(f"❌ Sisa Februari: {feb_remaining} hari")
    print(f"❌ Maret-November: {len(MONTHLY_PERIODS) - (len(existing) - feb_count)} bulan")
    print(f"\n📌 TOTAL TERSISA: {remaining_count} periode")
    print("="*70 + "\n")
    
    if remaining_count == 0:
        print("🎉 Semua periode sudah selesai!")
        response = input("Gabungkan semua file CSV? (y/n): ")
        if response.lower() == 'y':
            from combine_csv import combine_csv_files
            combine_csv_files("data_*.csv", "twitter__KaburAjaDulu__JAN_NOV_2025_COMBINED.csv")
        return
    
    # Estimasi waktu
    # Feb: ~5 menit per hari, Mar-Nov: ~15 menit per bulan
    feb_time = feb_remaining * 5
    monthly_time = (len(MONTHLY_PERIODS) - (len(existing) - feb_count)) * 15
    total_time = feb_time + monthly_time
    
    print(f"⏱️ Estimasi waktu:")
    print(f"   • Februari: {feb_remaining} hari × 5 menit = {feb_time} menit")
    print(f"   • Maret-Nov: bulan × 15 menit = {monthly_time} menit")
    print(f"   • TOTAL: ~{total_time} menit (~{total_time // 60} jam {total_time % 60} menit)")
    
    response = input("\n⚡ Lanjutkan scraping? (y/n): ")
    if response.lower() != 'y':
        print("❌ Dibatalkan")
        return
    
    # ===== MULAI SCRAPING =====
    
    print("\n" + "="*70)
    print("🚀 MULAI SCRAPING...")
    print("="*70)
    print("\n💡 TIPS:")
    print("   • Login manual SEKALI di run pertama")
    print("   • Cookie tersimpan otomatis")
    print("   • Februari scrape per hari (hindari rate limit)")
    print("   • Target 1500 tweets per hari untuk Februari")
    print("   • Target 3000 tweets per bulan untuk Mar-Nov")
    print("\n")
    
    success_count = 0
    failed_count = 0
    start_time = time.time()
    
    for i, period in enumerate(ALL_PERIODS, 1):
        label = period['label']
        
        # Skip jika sudah ada
        if label in existing:
            print(f"⏭️ SKIP ({i}/{len(ALL_PERIODS)}): {label} (sudah ada)\n")
            continue
        
        # Header periode
        is_feb = label.startswith("202502")
        period_type = "HARI" if is_feb else "BULAN"
        
        print("\n" + "="*70)
        print(f"📅 PERIODE {i}/{len(ALL_PERIODS)}: {period_type} {label}")
        print(f"📆 {period['start']}" + (f" s/d {period['end']}" if period['start'] != period['end'] else ""))
        print(f"🛡️ Mode: {period.get('mode', 'normal').upper()}")
        print("="*70 + "\n")
        
        # Scrape
        success = scrape_with_subprocess(period)
        
        if success:
            success_count += 1
            print(f"\n✅ {label} selesai!\n")
        else:
            failed_count += 1
            print(f"\n⚠️ {label} gagal/error\n")
            
            # Tanya user
            response = input(f"⚠️ Lanjut ke periode berikutnya? (y/n): ")
            if response.lower() != 'y':
                print("⏸️ Dihentikan")
                break
        
        # Cooldown antar periode
        if i < len(ALL_PERIODS):
            # Cooldown lebih pendek untuk per hari (30-60 detik)
            # Cooldown lebih panjang untuk per bulan (60-120 detik)
            if is_feb:
                cooldown = random.randint(30, 60)
            else:
                cooldown = random.randint(60, 120)
            
            print(f"⏸️ Cooldown {cooldown} detik...")
            time.sleep(cooldown)
    
    # Summary
    elapsed_time = time.time() - start_time
    elapsed_mins = int(elapsed_time / 60)
    elapsed_secs = int(elapsed_time % 60)
    
    print("\n" + "="*70)
    print("📊 RINGKASAN SCRAPING")
    print("="*70)
    print(f"⏱️ Waktu: {elapsed_mins} menit {elapsed_secs} detik")
    print(f"✅ Berhasil: {success_count} periode")
    print(f"❌ Gagal: {failed_count} periode")
    print(f"⏭️ Dilewati: {len(existing)} periode")
    print("="*70)
    
    # Gabungkan CSV
    if success_count > 0:
        print("\n")
        response = input("📊 Gabungkan semua file CSV? (y/n): ")
        if response.lower() == 'y':
            try:
                from combine_csv import combine_csv_files
                combine_csv_files("data_*.csv", "twitter__KaburAjaDulu__JAN_NOV_2025_COMBINED.csv")
                print("\n✅ File berhasil digabung!")
            except Exception as e:
                print(f"\n❌ Error: {e}")
    
    print("\n🎉 SELESAI!\n")

if __name__ == "__main__":
    main()
