"""
Script untuk menggabungkan beberapa file CSV hasil scraping Twitter
menjadi satu file besar dengan deduplikasi.

Cara pakai:
1. Scrape dengan filter waktu berbeda
2. Simpan setiap hasil dengan nama berbeda
3. Jalankan script ini untuk menggabungkan semua

Author: Generated for scraping project
"""

import glob
import os

import pandas as pd


def combine_csv_files(file_pattern="data_*.csv", output_file="twitter__KaburAjaDulu__COMBINED.csv"):
    """
    Menggabungkan beberapa file CSV menjadi satu dengan deduplikasi
    
    Parameters:
    - file_pattern: Pattern file yang akan digabungkan (contoh: "data_*.csv")
    - output_file: Nama file output
    """
    
    print("🔍 Mencari file CSV...")
    csv_files = glob.glob(file_pattern)
    
    if not csv_files:
        print(f"❌ Tidak ada file yang cocok dengan pattern '{file_pattern}'")
        print("\n💡 Tips:")
        print("   1. Pastikan file CSV ada di folder yang sama dengan script ini")
        print("   2. Atau ubah file_pattern sesuai nama file Anda")
        print("   Contoh: combine_csv_files('twitter__*.csv')")
        return
    
    print(f"📁 Ditemukan {len(csv_files)} file:")
    for f in csv_files:
        size = os.path.getsize(f) / 1024  # KB
        print(f"   - {f} ({size:.1f} KB)")
    
    print("\n📊 Menggabungkan data...")
    
    dataframes = []
    total_rows_before = 0
    
    for csv_file in csv_files:
        try:
            df = pd.read_csv(csv_file, encoding='utf-8-sig')
            rows = len(df)
            total_rows_before += rows
            dataframes.append(df)
            print(f"   ✓ {csv_file}: {rows} baris")
        except Exception as e:
            print(f"   ✗ Error membaca {csv_file}: {e}")
    
    if not dataframes:
        print("❌ Tidak ada data yang bisa digabungkan")
        return
    
    # Gabungkan semua dataframe
    print("\n🔗 Menggabungkan...")
    df_combined = pd.concat(dataframes, ignore_index=True)
    
    print(f"📊 Total baris sebelum deduplikasi: {len(df_combined)}")
    
    # Deduplikasi berdasarkan Tweet ID
    if 'Tweet ID' in df_combined.columns:
        df_combined.drop_duplicates(subset=['Tweet ID'], inplace=True, keep='first')
        print(f"🧹 Setelah deduplikasi: {len(df_combined)} baris")
        print(f"   (Terhapus {total_rows_before - len(df_combined)} duplikat)")
    else:
        print("⚠️  Kolom 'Tweet ID' tidak ditemukan, skip deduplikasi")
    
    # Urutkan berdasarkan tanggal jika ada
    if 'Date Posted' in df_combined.columns:
        try:
            df_combined['Date Posted'] = pd.to_datetime(df_combined['Date Posted'])
            df_combined.sort_values('Date Posted', ascending=False, inplace=True)
            print("📅 Data diurutkan berdasarkan tanggal (terbaru dulu)")
        except:
            print("⚠️  Tidak bisa mengurutkan berdasarkan tanggal")
    
    # Simpan hasil
    df_combined.to_csv(output_file, index=False, encoding='utf-8-sig')
    
    print(f"\n{'='*60}")
    print(f"✅ SUKSES!")
    print(f"{'='*60}")
    print(f"💾 File output: {output_file}")
    print(f"📊 Total tweets: {len(df_combined)}")
    print(f"📁 Ukuran file: {os.path.getsize(output_file) / 1024:.1f} KB")
    
    # Statistik tambahan
    if 'Username' in df_combined.columns:
        unique_users = df_combined['Username'].nunique()
        print(f"👥 Unique users: {unique_users}")
    
    if 'Is Verified' in df_combined.columns:
        verified_count = df_combined['Is Verified'].sum()
        print(f"✓ Verified users: {verified_count}")
    
    if 'Has Media' in df_combined.columns:
        media_count = df_combined['Has Media'].sum()
        print(f"📷 Tweets dengan media: {media_count}")
    
    print(f"{'='*60}\n")
    
    # Preview
    print("Preview 5 tweets pertama:")
    if 'Tweet Text' in df_combined.columns:
        preview_cols = ['Username', 'Tweet Text', 'Likes', 'Retweets']
        preview_cols = [col for col in preview_cols if col in df_combined.columns]
        print(df_combined[preview_cols].head())


if __name__ == "__main__":
    print("="*60)
    print("TWITTER SCRAPING - CSV COMBINER")
    print("="*60)
    print()
    
    # Contoh 1: Gabungkan semua file yang dimulai dengan "data_"
    # combine_csv_files("data_*.csv", "COMBINED_ALL.csv")
    
    # Contoh 2: Gabungkan semua file twitter__*
    # combine_csv_files("twitter__*.csv", "COMBINED_ALL.csv")
    
    # Contoh 3: Gabungkan file tertentu
    # Bisa juga manual list file:
    print("Pilih mode:")
    print("1. Gabungkan semua file 'data_*.csv'")
    print("2. Gabungkan semua file 'twitter__*.csv'")
    print("3. Input manual")
    
    choice = input("\nPilihan (1/2/3): ").strip()
    
    if choice == "1":
        combine_csv_files("data_*.csv", "twitter__KaburAjaDulu__COMBINED.csv")
    elif choice == "2":
        combine_csv_files("twitter__*.csv", "twitter__KaburAjaDulu__COMBINED.csv")
    elif choice == "3":
        pattern = input("Masukkan pattern file (contoh: data_*.csv): ").strip()
        output = input("Nama file output (contoh: combined.csv): ").strip()
        combine_csv_files(pattern, output)
    else:
        print("\n💡 Atau edit script ini dan panggil langsung:")
        print("   combine_csv_files('pattern_anda.csv', 'output.csv')")
        print("\nContoh penggunaan di Python:")
        print("-" * 60)
        print("from combine_csv import combine_csv_files")
        print()
        print("# Gabungkan semua file")
        print("combine_csv_files('data_*.csv', 'output.csv')")
        print("-" * 60)
