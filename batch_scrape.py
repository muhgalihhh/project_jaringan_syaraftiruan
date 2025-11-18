"""
Script untuk scraping Twitter dengan rentang waktu otomatis
untuk mendapatkan lebih banyak data (target 10,000+ tweets)

Cara kerja:
1. Membagi rentang waktu menjadi beberapa periode
2. Scrape setiap periode secara terpisah
3. Simpan hasil dengan nama file berbeda
4. Gabungkan semua hasil di akhir

PENTING: Script ini akan menjalankan scrap.py beberapa kali.
Pastikan Anda sudah login ke Twitter sebelum memulai!

Author: Generated for scraping project
"""

import os
import subprocess
import sys
import time
from datetime import datetime, timedelta

# Konfigurasi
SEARCH_LABEL = "KaburAjaDulu_Expanded_V2"  # Updated label untuk query yang lebih luas

# ============================================================
# KONFIGURASI PERIODE TRENDING #KaburAjaDulu
# ============================================================
# Tren "Kabur Aja Dulu" BOOMING di Januari - Februari 2025
# Script akan scrape dari awal booming sampai sekarang (18 Nov 2025)

START_DATE = "2025-01-01"  # Awal trending (Januari 2025)
END_DATE = "2025-11-18"    # Hari ini (18 November 2025)

# Untuk periode booming (Jan-Feb), gunakan interval lebih kecil untuk data lebih banyak
# Untuk periode setelahnya, bisa gunakan interval lebih besar
PERIOD_DAYS = 15           # Scrape per 15 hari (lebih detail untuk capture peak trending)

DELAY_BETWEEN_RUNS = 120   # Delay antar run (detik) - 2 menit untuk avoid rate limit

# CATATAN:
# - Periode Jan-Feb 2025 (peak trending) akan menghasilkan banyak data
# - Periode Mar-Nov 2025 (post-trending) akan lebih sedikit tapi tetap relevan
# - Total estimasi: ~10,000-20,000 tweets dari 11 bulan
# ============================================================

def generate_date_ranges(start_date, end_date, period_days=30):
    """Generate list of date ranges"""
    start = datetime.strptime(start_date, "%Y-%m-%d")
    end = datetime.strptime(end_date, "%Y-%m-%d")
    
    ranges = []
    current = start
    
    while current < end:
        period_end = min(current + timedelta(days=period_days), end)
        ranges.append({
            'start': current.strftime("%Y-%m-%d"),
            'end': period_end.strftime("%Y-%m-%d"),
            'label': f"{current.strftime('%Y%m')}"  # Label untuk nama file
        })
        current = period_end + timedelta(days=1)
    
    return ranges

def update_scrap_config(date_filter):
    """Update DATE_FILTER di scrap.py"""
    scrap_file = "scrap.py"
    
    # Baca file
    with open(scrap_file, 'r', encoding='utf-8') as f:
        content = f.read()
    
    # Update DATE_FILTER
    # Cari baris DATE_FILTER = ...
    import re
    pattern = r'DATE_FILTER = "[^"]*"'
    replacement = f'DATE_FILTER = "{date_filter}"'
    
    if re.search(pattern, content):
        content = re.sub(pattern, replacement, content)
    else:
        print("⚠️  Pattern DATE_FILTER tidak ditemukan, menggunakan fallback...")
        # Fallback: ganti baris yang mengandung DATE_FILTER =
        lines = content.split('\n')
        for i, line in enumerate(lines):
            if line.strip().startswith('DATE_FILTER ='):
                lines[i] = f'DATE_FILTER = "{date_filter}"  # Auto-updated by batch_scrape.py'
                break
        content = '\n'.join(lines)
    
    # Simpan kembali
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
    print("TWITTER BATCH SCRAPING - Untuk Mendapatkan 10,000+ Tweets")
    print("="*70)
    print()
    
    # Generate date ranges
    date_ranges = generate_date_ranges(START_DATE, END_DATE, PERIOD_DAYS)
    
    print(f"📅 Periode waktu yang akan di-scrape: {len(date_ranges)} periode")
    print(f"   Dari: {START_DATE} hingga {END_DATE}")
    print(f"   Interval: {PERIOD_DAYS} hari per periode\n")
    
    for i, range_info in enumerate(date_ranges, 1):
        print(f"   {i}. {range_info['start']} s/d {range_info['end']} (Label: {range_info['label']})")
    
    print(f"\n⏱️  Estimasi waktu total: ~{len(date_ranges) * 5} menit")
    print(f"   (Asumsi ~5 menit per periode, termasuk delay)\n")
    
    confirm = input("Lanjutkan? (y/n): ").strip().lower()
    if confirm != 'y':
        print("Dibatalkan.")
        return
    
    print("\n" + "="*70)
    print("MULAI SCRAPING")
    print("="*70 + "\n")
    
    output_files = []
    
    for i, range_info in enumerate(date_ranges, 1):
        print(f"\n{'#'*70}")
        print(f"# RUN {i}/{len(date_ranges)}: {range_info['start']} - {range_info['end']}")
        print(f"{'#'*70}\n")
        
        # Update DATE_FILTER di scrap.py
        date_filter = f"since:{range_info['start']} until:{range_info['end']}"
        update_scrap_config(date_filter)
        
        # Jalankan scrap.py
        print(f"🚀 Menjalankan scrap.py...")
        print(f"   (Login hanya perlu dilakukan sekali di run pertama)\n")
        
        try:
            # Jalankan scrap.py
            result = subprocess.run(
                [sys.executable, "scrap.py"],
                capture_output=False,  # Tampilkan output langsung
                text=True
            )
            
            if result.returncode != 0:
                print(f"⚠️  Warning: scrap.py exit dengan code {result.returncode}")
            
            # Rename file output
            original_file = f"twitter__{SEARCH_LABEL}__scraped_data.csv"
            new_file = f"data_{range_info['label']}_{range_info['start']}_{range_info['end']}.csv"
            
            if rename_output_file(original_file, new_file):
                output_files.append(new_file)
                print(f"✅ Run {i} selesai: {new_file}\n")
            else:
                print(f"⚠️  File output tidak ditemukan untuk run {i}\n")
            
        except Exception as e:
            print(f"❌ Error saat menjalankan run {i}: {e}")
            continue
        
        # Delay sebelum run berikutnya (kecuali run terakhir)
        if i < len(date_ranges):
            print(f"⏸️  Menunggu {DELAY_BETWEEN_RUNS} detik sebelum run berikutnya...")
            print(f"   (Untuk menghindari rate limit Twitter)")
            
            # Countdown
            for remaining in range(DELAY_BETWEEN_RUNS, 0, -10):
                print(f"   {remaining} detik tersisa...", end='\r')
                time.sleep(10)
            print("   Lanjut...                    \n")
    
    # Selesai - Gabungkan semua file
    print("\n" + "="*70)
    print("SCRAPING SELESAI - MENGGABUNGKAN DATA")
    print("="*70 + "\n")
    
    if output_files:
        print(f"📁 File yang berhasil di-scrape: {len(output_files)}")
        for f in output_files:
            if os.path.exists(f):
                size = os.path.getsize(f) / 1024
                print(f"   - {f} ({size:.1f} KB)")
        
        print("\n🔗 Menggabungkan semua file...")
        
        try:
            # Import dan jalankan combine function
            from combine_csv import combine_csv_files

            # Gabungkan dengan pattern yang match semua file output
            combine_csv_files("data_*.csv", "twitter__KaburAjaDulu__COMBINED_10K.csv")
            
        except ImportError:
            print("⚠️  File combine_csv.py tidak ditemukan.")
            print("   Anda bisa menggabungkan manual dengan:")
            print("   python combine_csv.py")
    else:
        print("❌ Tidak ada file yang berhasil di-scrape")
    
    print("\n" + "="*70)
    print("SELESAI!")
    print("="*70)
    print("\n💡 Catatan:")
    print("   - Jika total tweets masih kurang dari 10,000:")
    print("     1. Gunakan PERIOD_DAYS lebih kecil (misal 15 hari)")
    print("     2. Extend rentang waktu START_DATE lebih lama (misal 2023-01-01)")
    print("     3. Gunakan hashtag yang lebih populer")
    print(f"   - File individual tetap disimpan (data_*.csv) untuk backup")
    print(f"   - File gabungan: twitter__KaburAjaDulu__COMBINED_10K.csv\n")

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
