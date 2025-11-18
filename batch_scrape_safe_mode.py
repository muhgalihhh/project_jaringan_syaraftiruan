"""
🛡️ SAFE MODE SCRAPER - Untuk Periode RAMAI (Anti Rate-Limit)

Fitur:
- Delay lebih panjang (5-10 detik per scroll)
- Auto-save lebih sering (tiap 200 tweets)
- Target lebih rendah (2000 tweets)
- Max scroll dibatasi (300 scroll)
- Pause lebih lama (15-20 detik tiap 10 scroll)
- Bagi periode per hari untuk periode ramai

Cocok untuk:
- Tanggal dengan tweet banyak (trending days)
- Saat kena rate limit
- Akun Twitter baru
"""

import subprocess
import sys
import time
from datetime import datetime, timedelta
from pathlib import Path

# ==================== KONFIGURASI SAFE MODE ====================

# Periode RAMAI yang akan di-scrape per HARI (bukan per minggu)
# Untuk menghindari rate limit, scrape 1 hari saja tiap run
BUSY_PERIODS = [
    # Januari 2025 - Booming awal
    {"label": "202501_day_08", "start": "2025-01-08", "end": "2025-01-08"},  # Hari paling ramai
    {"label": "202501_day_09", "start": "2025-01-09", "end": "2025-01-09"},
    {"label": "202501_day_10", "start": "2025-01-10", "end": "2025-01-10"},
    
    # Februari 2025 - Puncak trending
    {"label": "202502_day_08", "start": "2025-02-08", "end": "2025-02-08"},  # Valentine week - ramai
    {"label": "202502_day_09", "start": "2025-02-09", "end": "2025-02-09"},
    {"label": "202502_day_10", "start": "2025-02-10", "end": "2025-02-10"},
    {"label": "202502_day_11", "start": "2025-02-11", "end": "2025-02-11"},
    {"label": "202502_day_12", "start": "2025-02-12", "end": "2025-02-12"},
    {"label": "202502_day_13", "start": "2025-02-13", "end": "2025-02-13"},
    {"label": "202502_day_14", "start": "2025-02-14", "end": "2025-02-14"},  # Valentine Day - sangat ramai
]

# Label untuk output
SEARCH_LABEL = "KaburAjaDulu_SafeMode"

# Waktu tunggu antar periode (menit) - beri Twitter "istirahat"
COOLDOWN_BETWEEN_PERIODS = 5  # 5 menit antar periode

# Skip periode yang sudah selesai? (cek file existing)
CHECK_EXISTING = True

# ==================== FUNGSI HELPER ====================

def check_existing_files():
    """Cek file CSV yang sudah ada"""
    existing = []
    for period in BUSY_PERIODS:
        label = period['label']
        start = period['start']
        end = period['end']
        
        # Format nama file
        filename = f"data_{label}_{start}_{end}.csv"
        
        if Path(filename).exists():
            file_size = Path(filename).stat().st_size
            print(f"✅ SUDAH ADA: {filename} ({file_size:,} bytes)")
            existing.append(label)
        else:
            print(f"❌ BELUM ADA: {filename}")
    
    return existing

def update_scrap_config(start_date, end_date, target_tweets=2000, max_scrolls=300, save_interval=200):
    """
    Update konfigurasi scrap.py untuk safe mode
    
    Args:
        start_date: Tanggal mulai (YYYY-MM-DD)
        end_date: Tanggal akhir (YYYY-MM-DD)
        target_tweets: Target tweets per run (default: 2000 untuk safe mode)
        max_scrolls: Max scroll count (default: 300 untuk safe mode)
        save_interval: Save interval (default: 200 untuk safe mode)
    """
    
    with open('scrap.py', 'r', encoding='utf-8') as f:
        content = f.read()
    
    # Update DATE_FILTER
    if 'DATE_FILTER = ""' in content or 'DATE_FILTER = "since:' in content:
        import re
        content = re.sub(
            r'DATE_FILTER = ".*?"',
            f'DATE_FILTER = "since:{start_date} until:{end_date}"',
            content
        )
    
    # Update SEARCH_LABEL
    if 'SEARCH_LABEL = ' in content:
        import re
        content = re.sub(
            r'SEARCH_LABEL = ".*?"',
            f'SEARCH_LABEL = "{SEARCH_LABEL}"',
            content
        )
    
    # Update TARGET_TWEETS (safe mode: 2000)
    if 'TARGET_TWEETS = ' in content:
        import re
        content = re.sub(
            r'TARGET_TWEETS = \d+',
            f'TARGET_TWEETS = {target_tweets}',
            content
        )
    
    # Update MAX_SCROLLS (safe mode: 300)
    if 'MAX_SCROLLS = ' in content:
        import re
        content = re.sub(
            r'MAX_SCROLLS = \d+',
            f'MAX_SCROLLS = {max_scrolls}',
            content
        )
    
    # Update SAVE_INTERVAL (safe mode: 200)
    if 'SAVE_INTERVAL = ' in content:
        import re
        content = re.sub(
            r'SAVE_INTERVAL = \d+',
            f'SAVE_INTERVAL = {save_interval}',
            content
        )
    
    with open('scrap.py', 'w', encoding='utf-8') as f:
        f.write(content)
    
    print(f"✅ Config updated: {start_date} to {end_date}")
    print(f"   Target: {target_tweets} tweets, Max scrolls: {max_scrolls}, Save every: {save_interval}")

def rename_output_file(label, start_date, end_date):
    """Rename file output dari scrap.py"""
    
    # File default dari scrap.py
    default_filename = f"twitter__{SEARCH_LABEL}__scraped_data.csv"
    
    # File baru dengan label periode
    new_filename = f"data_{label}_{start_date}_{end_date}.csv"
    
    if Path(default_filename).exists():
        Path(default_filename).rename(new_filename)
        print(f"✅ Renamed: {default_filename} -> {new_filename}")
        return new_filename
    else:
        print(f"⚠️ File not found: {default_filename}")
        return None

def run_scraping_for_period(period_info, period_num, total_periods):
    """Jalankan scraping untuk 1 periode"""
    
    label = period_info['label']
    start = period_info['start']
    end = period_info['end']
    
    print("\n" + "="*70)
    print(f"🚀 PERIODE {period_num}/{total_periods}: {label}")
    print(f"📅 Tanggal: {start} to {end}")
    print(f"🛡️ SAFE MODE: Target 2000 tweets, Max 300 scrolls, Save tiap 200")
    print("="*70 + "\n")
    
    # Update config scrap.py
    update_scrap_config(start, end, target_tweets=2000, max_scrolls=300, save_interval=200)
    
    # Jalankan scrap.py
    print("⏳ Starting scrap.py...")
    print("📌 TIPS: Login manual saat browser terbuka, lalu biarkan berjalan otomatis\n")
    
    try:
        # Run subprocess
        result = subprocess.run(
            [sys.executable, "scrap.py"],
            capture_output=False,
            text=True
        )
        
        if result.returncode == 0:
            print(f"\n✅ Scraping selesai untuk periode {label}")
        else:
            print(f"\n⚠️ Scraping error (exit code: {result.returncode})")
            print("💡 Jangan khawatir, data yang sudah di-scrape tetap tersimpan!")
            
    except Exception as e:
        print(f"\n❌ Error running scrap.py: {e}")
        return False
    
    # Tunggu sebentar
    time.sleep(2)
    
    # Rename file output
    output_file = rename_output_file(label, start, end)
    
    if output_file:
        print(f"✅ Data tersimpan: {output_file}\n")
        return True
    else:
        print(f"⚠️ Output file tidak ditemukan\n")
        return False

def combine_all_csv():
    """Gabungkan semua file CSV hasil scraping"""
    
    print("\n" + "="*70)
    print("📊 MENGGABUNGKAN SEMUA FILE CSV...")
    print("="*70 + "\n")
    
    try:
        from combine_csv import combine_csv_files

        # Gabung semua file data_*.csv
        pattern = "data_*.csv"
        output = "twitter__KaburAjaDulu__SAFE_MODE_COMBINED.csv"
        
        result = combine_csv_files(pattern, output)
        
        if result:
            print(f"\n✅ Semua file berhasil digabung ke: {output}")
            return True
        else:
            print(f"\n⚠️ Gagal menggabungkan file")
            return False
            
    except Exception as e:
        print(f"\n❌ Error saat menggabungkan: {e}")
        return False

# ==================== MAIN EXECUTION ====================

def main():
    print("\n" + "="*70)
    print("🛡️ SAFE MODE BATCH SCRAPER - Anti Rate Limit")
    print("="*70)
    print("\n📋 Fitur Safe Mode:")
    print("   • Delay lebih panjang (5-10 detik)")
    print("   • Target rendah (2000 tweets per hari)")
    print("   • Save lebih sering (tiap 200 tweets)")
    print("   • Pause lebih lama (15-20 detik tiap 10 scroll)")
    print("   • Scrape per HARI untuk periode ramai")
    print("\n⏱️ Estimasi waktu: ~3-5 menit per hari")
    print(f"📊 Total periode: {len(BUSY_PERIODS)} hari")
    print(f"⏰ Total estimasi: ~{len(BUSY_PERIODS) * 4} menit (~{len(BUSY_PERIODS) * 4 // 60} jam)\n")
    
    # Cek file yang sudah ada
    if CHECK_EXISTING:
        print("\n🔍 Mengecek file yang sudah ada...\n")
        existing = check_existing_files()
        print(f"\n✅ Sudah ada: {len(existing)} file")
        print(f"❌ Belum ada: {len(BUSY_PERIODS) - len(existing)} file\n")
    else:
        existing = []
    
    # Confirm
    response = input("⚡ Lanjutkan scraping? (y/n): ")
    if response.lower() != 'y':
        print("❌ Dibatalkan")
        return
    
    # Loop tiap periode
    success_count = 0
    failed_count = 0
    
    for i, period in enumerate(BUSY_PERIODS, 1):
        label = period['label']
        
        # Skip jika sudah ada
        if CHECK_EXISTING and label in existing:
            print(f"\n⏭️ SKIP periode {i}/{len(BUSY_PERIODS)}: {label} (sudah ada)")
            continue
        
        # Scrape periode ini
        success = run_scraping_for_period(period, i, len(BUSY_PERIODS))
        
        if success:
            success_count += 1
        else:
            failed_count += 1
            
            # Tanya user mau lanjut atau stop
            response = input(f"\n⚠️ Error di periode {label}. Lanjut ke periode berikutnya? (y/n): ")
            if response.lower() != 'y':
                print("⏸️ Scraping dihentikan oleh user")
                break
        
        # Cooldown antar periode (kecuali periode terakhir)
        if i < len(BUSY_PERIODS):
            print(f"\n⏸️ Cooldown {COOLDOWN_BETWEEN_PERIODS} menit sebelum periode berikutnya...")
            print("💡 Beri Twitter 'istirahat' untuk hindari rate limit")
            time.sleep(COOLDOWN_BETWEEN_PERIODS * 60)
    
    # Summary
    print("\n" + "="*70)
    print("📊 RINGKASAN SCRAPING")
    print("="*70)
    print(f"✅ Berhasil: {success_count} periode")
    print(f"❌ Gagal: {failed_count} periode")
    print(f"⏭️ Dilewati: {len(existing)} periode (sudah ada)")
    print("="*70)
    
    # Gabungkan semua CSV
    if success_count > 0:
        response = input("\n📊 Gabungkan semua file CSV? (y/n): ")
        if response.lower() == 'y':
            combine_all_csv()
    
    print("\n✅ SELESAI! 🎉\n")

if __name__ == "__main__":
    main()
