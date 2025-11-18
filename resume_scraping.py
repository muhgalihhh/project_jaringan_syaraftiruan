"""
Script untuk MELANJUTKAN scraping yang terinterupsi/error
Digunakan ketika batch_scrape_trending.py berhenti di tengah jalan

Cara pakai:
1. Cek file mana yang sudah berhasil di-scrape
2. Edit SKIP_UNTIL_PERIOD di bawah
3. Jalankan script ini

Author: Helper script untuk resume scraping
"""

import os
import subprocess
import sys
import time
from datetime import datetime, timedelta

# Konfigurasi
SEARCH_LABEL = "KaburAjaDulu_Expanded_V2"
DELAY_BETWEEN_RUNS = 120  # 2 menit

# ============================================================
# KONFIGURASI RESUME
# ============================================================

# Cek file CSV yang sudah ada, lalu set SKIP_UNTIL_PERIOD
# Contoh: Jika sudah ada sampai data_202502_week1_..., 
#         maka set SKIP_UNTIL_PERIOD = "202502_week2"

SKIP_UNTIL_PERIOD = "202502_week2"  # <-- EDIT INI sesuai periode terakhir yang BELUM berhasil

# ============================================================

# Definisi semua periode (sama seperti batch_scrape_trending.py)
BOOMING_PERIODS = [
    {"start": "2025-01-01", "end": "2025-01-07", "label": "202501_week1"},
    {"start": "2025-01-08", "end": "2025-01-14", "label": "202501_week2"},
    {"start": "2025-01-15", "end": "2025-01-21", "label": "202501_week3"},
    {"start": "2025-01-22", "end": "2025-01-31", "label": "202501_week4"},
    {"start": "2025-02-01", "end": "2025-02-07", "label": "202502_week1"},
    {"start": "2025-02-08", "end": "2025-02-14", "label": "202502_week2"},
    {"start": "2025-02-15", "end": "2025-02-21", "label": "202502_week3"},
    {"start": "2025-02-22", "end": "2025-02-28", "label": "202502_week4"},
]

POST_BOOMING_PERIODS = [
    {"start": "2025-03-01", "end": "2025-03-31", "label": "202503"},
    {"start": "2025-04-01", "end": "2025-04-30", "label": "202504"},
    {"start": "2025-05-01", "end": "2025-05-31", "label": "202505"},
    {"start": "2025-06-01", "end": "2025-06-30", "label": "202506"},
    {"start": "2025-07-01", "end": "2025-07-31", "label": "202507"},
    {"start": "2025-08-01", "end": "2025-08-31", "label": "202508"},
    {"start": "2025-09-01", "end": "2025-09-30", "label": "202509"},
    {"start": "2025-10-01", "end": "2025-10-31", "label": "202510"},
    {"start": "2025-11-01", "end": "2025-11-18", "label": "202511"},
]

ALL_PERIODS = BOOMING_PERIODS + POST_BOOMING_PERIODS

def update_scrap_config(date_filter):
    """Update DATE_FILTER di scrap.py"""
    scrap_file = "scrap.py"
    
    with open(scrap_file, 'r', encoding='utf-8') as f:
        content = f.read()
    
    import re
    pattern = r'DATE_FILTER = "[^"]*"'
    replacement = f'DATE_FILTER = "{date_filter}"'
    
    if re.search(pattern, content):
        content = re.sub(pattern, replacement, content)
    else:
        lines = content.split('\n')
        for i, line in enumerate(lines):
            if line.strip().startswith('DATE_FILTER ='):
                lines[i] = f'DATE_FILTER = "{date_filter}"  # Auto-updated by resume_scraping.py'
                break
        content = '\n'.join(lines)
    
    with open(scrap_file, 'w', encoding='utf-8') as f:
        f.write(content)
    
    print(f"✓ Updated DATE_FILTER = '{date_filter}'")

def rename_output_file(original_name, new_name):
    """Rename file output"""
    if os.path.exists(original_name):
        os.rename(original_name, new_name)
        print(f"✓ Renamed: {original_name} -> {new_name}")
        return True
    return False

def check_existing_files():
    """Cek file mana yang sudah berhasil di-scrape"""
    existing = []
    for period in ALL_PERIODS:
        pattern = f"data_{period['label']}_*.csv"
        import glob
        files = glob.glob(pattern)
        if files:
            existing.append(period['label'])
    return existing

def find_start_index():
    """Cari index periode untuk mulai resume"""
    for i, period in enumerate(ALL_PERIODS):
        if period['label'] == SKIP_UNTIL_PERIOD:
            return i
    return 0  # Mulai dari awal jika tidak ketemu

def main():
    print("="*70)
    print("RESUME SCRAPING - Lanjutkan dari Periode Tertentu")
    print("="*70)
    print()
    
    # Cek file yang sudah ada
    existing = check_existing_files()
    print(f"📁 File yang sudah berhasil di-scrape: {len(existing)}")
    for label in existing:
        print(f"   ✓ {label}")
    
    print()
    
    # Tentukan dari mana mulai
    start_idx = find_start_index()
    remaining_periods = ALL_PERIODS[start_idx:]
    
    print(f"🔄 Akan melanjutkan dari periode: {SKIP_UNTIL_PERIOD}")
    print(f"📊 Sisa periode yang akan di-scrape: {len(remaining_periods)}")
    print()
    
    for i, period in enumerate(remaining_periods, 1):
        print(f"   {i}. {period['start']} - {period['end']} ({period['label']})")
    
    print()
    print(f"⏱️  Estimasi waktu: ~{len(remaining_periods) * 3} menit")
    print()
    
    confirm = input("Lanjutkan scraping? (y/n): ").strip().lower()
    if confirm != 'y':
        print("Dibatalkan.")
        return
    
    print("\n" + "="*70)
    print("MULAI RESUME SCRAPING")
    print("="*70 + "\n")
    
    output_files = []
    
    for i, period in enumerate(remaining_periods, 1):
        total_idx = start_idx + i
        is_booming = total_idx <= len(BOOMING_PERIODS)
        period_type = "BOOMING" if is_booming else "POST-BOOMING"
        
        print(f"\n{'#'*70}")
        print(f"# RUN {i}/{len(remaining_periods)}: {period['start']} - {period['end']} [{period_type}]")
        print(f"# (Periode {total_idx}/{len(ALL_PERIODS)} total)")
        print(f"{'#'*70}\n")
        
        # Cek apakah file sudah ada
        expected_file = f"data_{period['label']}_{period['start']}_{period['end']}.csv"
        if os.path.exists(expected_file):
            print(f"⏭️  File sudah ada, skip: {expected_file}\n")
            output_files.append(expected_file)
            continue
        
        # Update DATE_FILTER
        date_filter = f"since:{period['start']} until:{period['end']}"
        update_scrap_config(date_filter)
        
        # Jalankan scrap.py
        print(f"🚀 Menjalankan scrap.py...")
        if i == 1:
            print(f"   (Login mungkin perlu dilakukan lagi)\n")
        
        try:
            result = subprocess.run(
                [sys.executable, "scrap.py"],
                capture_output=False,
                text=True
            )
            
            if result.returncode != 0:
                print(f"⚠️  Warning: scrap.py exit dengan code {result.returncode}")
            
            # Rename file output
            original_file = f"twitter__{SEARCH_LABEL}__scraped_data.csv"
            new_file = expected_file
            
            if rename_output_file(original_file, new_file):
                output_files.append(new_file)
                print(f"✅ Run {i} selesai: {new_file}\n")
            else:
                print(f"⚠️  File output tidak ditemukan untuk run {i}\n")
        
        except Exception as e:
            print(f"❌ Error saat menjalankan run {i}: {e}")
            print(f"\n💡 Untuk melanjutkan lagi nanti:")
            print(f"   1. Edit SKIP_UNTIL_PERIOD = \"{period['label']}\"")
            print(f"   2. Jalankan: python resume_scraping.py")
            return
        
        # Delay sebelum run berikutnya
        if i < len(remaining_periods):
            print(f"⏸️  Menunggu {DELAY_BETWEEN_RUNS} detik sebelum run berikutnya...")
            
            for remaining in range(DELAY_BETWEEN_RUNS, 0, -10):
                print(f"   {remaining} detik tersisa...", end='\r')
                time.sleep(10)
            print("   Lanjut...                    \n")
    
    # Gabungkan hasil
    print("\n" + "="*70)
    print("SCRAPING SELESAI - MENGGABUNGKAN DATA")
    print("="*70 + "\n")
    
    all_existing = check_existing_files()
    print(f"📁 Total file yang berhasil: {len(all_existing)}")
    
    if len(all_existing) == len(ALL_PERIODS):
        print("✅ Semua periode sudah lengkap!")
    else:
        print(f"⚠️  Masih ada {len(ALL_PERIODS) - len(all_existing)} periode yang belum selesai")
    
    print("\n🔗 Menggabungkan semua file...")
    
    try:
        from combine_csv import combine_csv_files
        combine_csv_files("data_*.csv", "twitter__KaburAjaDulu__JAN_NOV_2025_COMBINED.csv")
    except ImportError:
        print("⚠️  File combine_csv.py tidak ditemukan.")
        print("   Gabungkan manual dengan: python combine_csv.py")
    
    print("\n" + "="*70)
    print("SELESAI!")
    print("="*70)

if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print("\n\n⚠️  Scraping dibatalkan oleh user (Ctrl+C)")
        print("   Jalankan lagi untuk melanjutkan.")
    except Exception as e:
        print(f"\n❌ Error: {e}")
        import traceback
        traceback.print_exc()
