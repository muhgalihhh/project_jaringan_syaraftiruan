"""
Script khusus untuk scraping tren #KaburAjaDulu
dengan pembagian periode BOOMING vs POST-BOOMING

Periode:
- BOOMING: Januari - Februari 2025 (scrape lebih detail, per 7 hari)
- POST-BOOMING: Maret - November 2025 (scrape per 30 hari)

Tujuan: Mendapatkan data maksimal pada periode peak trending
"""

import os
import subprocess
import sys
import time
from datetime import datetime, timedelta

# Konfigurasi
SEARCH_LABEL = "KaburAjaDulu_Expanded_V2"  # Updated label untuk query yang lebih luas
DELAY_BETWEEN_RUNS = 120  # 2 menit delay antar run

# ============================================================
# DEFINISI PERIODE SCRAPING
# ============================================================

# PERIODE 1: BOOMING (Januari - Februari 2025)
# Scrape dengan interval kecil (7 hari) untuk data lebih banyak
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

# PERIODE 2: POST-BOOMING (Maret - November 2025)
# Scrape dengan interval besar (30 hari) karena sudah tidak se-viral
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

# Gabungkan semua periode
ALL_PERIODS = BOOMING_PERIODS + POST_BOOMING_PERIODS

# ============================================================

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
                lines[i] = f'DATE_FILTER = "{date_filter}"  # Auto-updated by batch_scrape_trending.py'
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

def main():
    print("="*70)
    print("TWITTER SCRAPING - TREN #KaburAjaDulu (Jan-Nov 2025)")
    print("="*70)
    print()
    print("📅 Periode Scraping:")
    print(f"   BOOMING (detail):      Jan-Feb 2025 ({len(BOOMING_PERIODS)} periode per minggu)")
    print(f"   POST-BOOMING (normal): Mar-Nov 2025 ({len(POST_BOOMING_PERIODS)} periode per bulan)")
    print(f"   TOTAL: {len(ALL_PERIODS)} periode\n")
    
    print("📊 Estimasi:")
    print(f"   - Periode BOOMING (Jan-Feb): ~5,000-10,000 tweets (peak trending)")
    print(f"   - Periode POST-BOOMING (Mar-Nov): ~3,000-5,000 tweets")
    print(f"   - TOTAL ESTIMASI: ~10,000-15,000 tweets\n")
    
    print(f"⏱️  Estimasi waktu: ~{len(ALL_PERIODS) * 3} menit ({len(ALL_PERIODS)} periode × ~3 menit/periode)")
    print()
    
    confirm = input("Lanjutkan scraping? (y/n): ").strip().lower()
    if confirm != 'y':
        print("Dibatalkan.")
        return
    
    print("\n" + "="*70)
    print("MULAI SCRAPING")
    print("="*70 + "\n")
    
    output_files = []
    
    for i, period in enumerate(ALL_PERIODS, 1):
        is_booming = i <= len(BOOMING_PERIODS)
        period_type = "BOOMING" if is_booming else "POST-BOOMING"
        
        print(f"\n{'#'*70}")
        print(f"# RUN {i}/{len(ALL_PERIODS)}: {period['start']} - {period['end']} [{period_type}]")
        print(f"{'#'*70}\n")
        
        # Update DATE_FILTER
        date_filter = f"since:{period['start']} until:{period['end']}"
        update_scrap_config(date_filter)
        
        # Jalankan scrap.py
        print(f"🚀 Menjalankan scrap.py...")
        if i == 1:
            print(f"   (Login hanya perlu dilakukan sekali di run pertama)\n")
        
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
            new_file = f"data_{period['label']}_{period['start']}_{period['end']}.csv"
            
            if rename_output_file(original_file, new_file):
                output_files.append(new_file)
                print(f"✅ Run {i} selesai: {new_file}\n")
            else:
                print(f"⚠️  File output tidak ditemukan untuk run {i}\n")
        
        except Exception as e:
            print(f"❌ Error saat menjalankan run {i}: {e}")
            continue
        
        # Delay sebelum run berikutnya
        if i < len(ALL_PERIODS):
            print(f"⏸️  Menunggu {DELAY_BETWEEN_RUNS} detik sebelum run berikutnya...")
            print(f"   (Untuk menghindari rate limit Twitter)")
            
            for remaining in range(DELAY_BETWEEN_RUNS, 0, -10):
                print(f"   {remaining} detik tersisa...", end='\r')
                time.sleep(10)
            print("   Lanjut...                    \n")
    
    # Gabungkan hasil
    print("\n" + "="*70)
    print("SCRAPING SELESAI - MENGGABUNGKAN DATA")
    print("="*70 + "\n")
    
    if output_files:
        print(f"📁 File yang berhasil di-scrape: {len(output_files)}")
        
        total_size = 0
        for f in output_files:
            if os.path.exists(f):
                size = os.path.getsize(f) / 1024
                total_size += size
                print(f"   - {f} ({size:.1f} KB)")
        
        print(f"\n📊 Total ukuran data: {total_size:.1f} KB ({total_size/1024:.2f} MB)")
        
        print("\n🔗 Menggabungkan semua file...")
        
        try:
            from combine_csv import combine_csv_files
            combine_csv_files("data_*.csv", "twitter__KaburAjaDulu__JAN_NOV_2025_COMBINED.csv")
        except ImportError:
            print("⚠️  File combine_csv.py tidak ditemukan.")
            print("   Anda bisa menggabungkan manual dengan:")
            print("   python combine_csv.py")
    else:
        print("❌ Tidak ada file yang berhasil di-scrape")
    
    print("\n" + "="*70)
    print("SELESAI!")
    print("="*70)
    print("\n📊 Ringkasan:")
    print(f"   - Periode BOOMING (Jan-Feb 2025): {len(BOOMING_PERIODS)} periode mingguan")
    print(f"   - Periode POST-BOOMING (Mar-Nov 2025): {len(POST_BOOMING_PERIODS)} periode bulanan")
    print(f"   - Total file individual: {len(output_files)}")
    print(f"   - File gabungan: twitter__KaburAjaDulu__JAN_NOV_2025_COMBINED.csv")
    print()
    print("💡 Tips:")
    print("   - File individual tetap tersimpan untuk analisis per periode")
    print("   - Anda bisa membandingkan volume tweet Jan-Feb vs Mar-Nov")
    print("   - Data Jan-Feb (peak) paling berguna untuk analisis tren\n")

if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print("\n\n⚠️  Scraping dibatalkan oleh user (Ctrl+C)")
        print("   File yang sudah berhasil tetap tersimpan.")
    except Exception as e:
        print(f"\n❌ Error: {e}")
        import traceback
        traceback.print_exc()
