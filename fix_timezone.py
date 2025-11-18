"""
🕐 SCRIPT UNTUK MEMPERBAIKI TIMEZONE
Mengkonversi waktu dari UTC ke WIB (UTC+7) pada file CSV yang sudah ada

File yang akan diperbaiki:
- Data Gagal/data_202502_day08_*.csv sampai day18
- Semua file yang waktu nya masih dalam UTC
"""

import shutil
from datetime import datetime, timedelta, timezone
from pathlib import Path

import pandas as pd


def convert_utc_to_wib(utc_time_str):
    """Konversi string waktu UTC ke WIB"""
    try:
        if utc_time_str == "N/A" or pd.isna(utc_time_str):
            return "N/A"
        
        # Parse waktu UTC
        dt_utc = datetime.strptime(utc_time_str, '%Y-%m-%d %H:%M:%S')
        
        # Tambahkan info timezone UTC
        dt_utc = dt_utc.replace(tzinfo=timezone.utc)
        
        # Konversi ke WIB (UTC+7)
        dt_wib = dt_utc.astimezone(timezone(timedelta(hours=7)))
        
        # Return dalam format string
        return dt_wib.strftime('%Y-%m-%d %H:%M:%S')
    except Exception as e:
        print(f"⚠️  Error konversi waktu '{utc_time_str}': {e}")
        return utc_time_str

def fix_csv_timezone(csv_path):
    """Perbaiki timezone dalam satu file CSV"""
    
    try:
        # Baca CSV
        print(f"\n📂 Memproses: {csv_path}")
        df = pd.read_csv(csv_path)
        
        # Cek apakah kolom 'Date Posted' ada
        if 'Date Posted' not in df.columns:
            print(f"   ⚠️  Kolom 'Date Posted' tidak ditemukan, skip file ini")
            return False
        
        # Backup file asli
        backup_path = str(csv_path).replace('.csv', '_UTC_BACKUP.csv')
        shutil.copy2(csv_path, backup_path)
        print(f"   💾 Backup dibuat: {backup_path}")
        
        # Hitung berapa banyak data
        total_rows = len(df)
        
        # Konversi semua waktu
        print(f"   🔄 Mengkonversi {total_rows} baris...")
        df['Date Posted'] = df['Date Posted'].apply(convert_utc_to_wib)
        
        # Simpan file yang sudah diperbaiki
        df.to_csv(csv_path, index=False)
        print(f"   ✅ Berhasil! File sudah diupdate dengan waktu WIB")
        
        # Tampilkan contoh
        sample = df[df['Date Posted'] != 'N/A'].head(3)
        if not sample.empty:
            print(f"\n   📋 Sample data (setelah konversi ke WIB):")
            for idx, row in sample.iterrows():
                print(f"      - {row['Date Posted']} | {row['Username']} | {row['Tweet Text'][:50]}...")
        
        return True
        
    except Exception as e:
        print(f"   ❌ Error: {e}")
        return False

def main():
    print("="*70)
    print("🕐 PERBAIKAN TIMEZONE UTC → WIB")
    print("="*70)
    
    # List file yang perlu diperbaiki
    files_to_fix = []
    
    # 1. File di folder "Data Gagal"
    gagal_folder = Path("Data Gagal")
    if gagal_folder.exists():
        csv_files = list(gagal_folder.glob("data_202502_day*.csv"))
        files_to_fix.extend(csv_files)
    
    # 2. File di root folder (jika ada yang perlu diperbaiki)
    root_files = [
        "data_202501_week1_2025-01-01_2025-01-07.csv",
        "data_202501_week2_2025-01-08_2025-01-14.csv",
        "data_202501_week3_2025-01-15_2025-01-21.csv",
        "data_202501_week4_2025-01-22_2025-01-31.csv",
        "data_202502_week1_2025-02-01_2025-02-07.csv",
    ]
    
    for filename in root_files:
        filepath = Path(filename)
        if filepath.exists():
            files_to_fix.append(filepath)
    
    if not files_to_fix:
        print("\n❌ Tidak ada file CSV yang ditemukan!")
        return
    
    print(f"\n📊 Ditemukan {len(files_to_fix)} file yang akan diperbaiki:\n")
    for f in files_to_fix:
        print(f"   • {f}")
    
    print("\n" + "="*70)
    user_input = input("\n⚠️  Lanjutkan konversi? File asli akan di-backup dengan suffix '_UTC_BACKUP.csv' (y/n): ")
    
    if user_input.lower() != 'y':
        print("\n❌ Dibatalkan oleh user")
        return
    
    print("\n🚀 Memulai konversi...\n")
    
    success_count = 0
    for csv_file in files_to_fix:
        if fix_csv_timezone(csv_file):
            success_count += 1
        print("-"*70)
    
    print("\n" + "="*70)
    print(f"✅ SELESAI! {success_count}/{len(files_to_fix)} file berhasil dikonversi")
    print("="*70)
    
    print("\n📝 CATATAN:")
    print("   • File backup disimpan dengan suffix '_UTC_BACKUP.csv'")
    print("   • Semua waktu sekarang dalam zona WIB (UTC+7)")
    print("   • Jika ada masalah, restore dari file backup")

if __name__ == "__main__":
    main()
