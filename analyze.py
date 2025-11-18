"""
ANALISIS DATA TWITTER - #KaburAjaDulu
Script untuk menganalisis data hasil scraping Twitter

Pastikan sudah menjalankan scrap.py terlebih dahulu!
"""

import re
from collections import Counter

import matplotlib.pyplot as plt
import pandas as pd
from wordcloud import WordCloud

# Nama file hasil scraping
FILE_NAME = "twitter__KaburAjaDulu__scraped_data.csv"

try:
    # Baca data CSV
    df = pd.read_csv(FILE_NAME)
    print(f"✅ Data berhasil dimuat: {len(df)} tweets\n")
    
    # ===== 1. STATISTIK DASAR =====
    print("="*60)
    print("📊 STATISTIK DASAR")
    print("="*60)
    print(f"Total Tweets: {len(df)}")
    print(f"Total Users Unique: {df['Username'].nunique()}")
    print(f"Tweets dengan Media: {df['Has Media'].sum()}")
    print(f"Tweets dari Verified Users: {df['Is Verified'].sum()}")
    print()
    
    # ===== 2. TOP ENGAGEMENT =====
    print("="*60)
    print("🔥 TOP 10 TWEETS DENGAN ENGAGEMENT TERTINGGI")
    print("="*60)
    
    # Hitung total engagement
    df['Total Engagement'] = df['Likes'] + df['Retweets'] + df['Replies']
    top_tweets = df.nlargest(10, 'Total Engagement')[['Username', 'Tweet Text', 'Likes', 'Retweets', 'Replies', 'Total Engagement']]
    
    for idx, row in top_tweets.iterrows():
        print(f"\n@{row['Username']}")
        print(f"Tweet: {row['Tweet Text'][:100]}...")
        print(f"❤️ {row['Likes']} | 🔄 {row['Retweets']} | 💬 {row['Replies']} | 📊 Total: {row['Total Engagement']}")
    
    # ===== 3. TOP USERS =====
    print("\n" + "="*60)
    print("👥 TOP 10 USERS PALING AKTIF")
    print("="*60)
    
    top_users = df['Username'].value_counts().head(10)
    for user, count in top_users.items():
        print(f"@{user}: {count} tweets")
    
    # ===== 4. ANALISIS WAKTU POSTING =====
    print("\n" + "="*60)
    print("⏰ ANALISIS WAKTU POSTING")
    print("="*60)
    
    # Konversi tanggal
    df['Date Posted'] = pd.to_datetime(df['Date Posted'], errors='coerce')
    df['Hour'] = df['Date Posted'].dt.hour
    df['Date'] = df['Date Posted'].dt.date
    
    # Tweets per jam
    hourly_tweets = df['Hour'].value_counts().sort_index()
    print("\nTweets per jam:")
    for hour, count in hourly_tweets.items():
        print(f"{hour:02d}:00 - {count} tweets {'█' * (count // 2)}")
    
    # ===== 5. ANALISIS KATA =====
    print("\n" + "="*60)
    print("📝 KATA-KATA YANG PALING SERING MUNCUL")
    print("="*60)
    
    # Gabungkan semua teks
    all_text = ' '.join(df['Tweet Text'].astype(str))
    
    # Bersihkan dan tokenize
    words = re.findall(r'\b\w+\b', all_text.lower())
    
    # Filter kata umum (stopwords sederhana)
    stopwords = ['yang', 'dan', 'di', 'ke', 'dari', 'untuk', 'ini', 'itu', 'pada', 
                 'dengan', 'adalah', 'the', 'a', 'to', 'in', 'of', 'and', 'is', 
                 'it', 'for', 'on', 'at', 'by', 'rt', 'https', 'http', 'co']
    
    words_filtered = [w for w in words if len(w) > 3 and w not in stopwords]
    
    # Hitung frekuensi
    word_freq = Counter(words_filtered).most_common(20)
    
    print("\nTop 20 kata:")
    for word, count in word_freq:
        print(f"{word}: {count} kali {'█' * (count // 5)}")
    
    # ===== 6. ANALISIS HASHTAG =====
    print("\n" + "="*60)
    print("#️⃣ HASHTAG YANG SERING MUNCUL")
    print("="*60)
    
    # Extract hashtags
    all_hashtags = []
    for text in df['Tweet Text'].astype(str):
        hashtags = re.findall(r'#\w+', text.lower())
        all_hashtags.extend(hashtags)
    
    hashtag_freq = Counter(all_hashtags).most_common(15)
    
    for hashtag, count in hashtag_freq:
        print(f"{hashtag}: {count} kali")
    
    # ===== 7. STATISTIK ENGAGEMENT =====
    print("\n" + "="*60)
    print("📈 STATISTIK ENGAGEMENT")
    print("="*60)
    
    print(f"\nRata-rata per tweet:")
    print(f"❤️ Likes: {df['Likes'].mean():.2f}")
    print(f"🔄 Retweets: {df['Retweets'].mean():.2f}")
    print(f"💬 Replies: {df['Replies'].mean():.2f}")
    print(f"👁️ Views: {df['Views'].mean():.2f}")
    
    print(f"\nTotal keseluruhan:")
    print(f"❤️ Total Likes: {df['Likes'].sum():,}")
    print(f"🔄 Total Retweets: {df['Retweets'].sum():,}")
    print(f"💬 Total Replies: {df['Replies'].sum():,}")
    print(f"👁️ Total Views: {df['Views'].sum():,}")
    
    # ===== 8. SAVE VISUALIZATIONS (OPTIONAL) =====
    print("\n" + "="*60)
    print("📊 MEMBUAT VISUALISASI...")
    print("="*60)
    
    try:
        # Visualisasi 1: Engagement Distribution
        fig, axes = plt.subplots(2, 2, figsize=(15, 10))
        
        df['Likes'].hist(bins=30, ax=axes[0, 0], color='#E1306C')
        axes[0, 0].set_title('Distribusi Likes')
        axes[0, 0].set_xlabel('Likes')
        
        df['Retweets'].hist(bins=30, ax=axes[0, 1], color='#1DA1F2')
        axes[0, 1].set_title('Distribusi Retweets')
        axes[0, 1].set_xlabel('Retweets')
        
        df['Replies'].hist(bins=30, ax=axes[1, 0], color='#657786')
        axes[1, 0].set_title('Distribusi Replies')
        axes[1, 0].set_xlabel('Replies')
        
        hourly_tweets.plot(kind='bar', ax=axes[1, 1], color='#1DA1F2')
        axes[1, 1].set_title('Tweets per Jam')
        axes[1, 1].set_xlabel('Jam')
        axes[1, 1].set_ylabel('Jumlah Tweets')
        
        plt.tight_layout()
        plt.savefig('twitter_analysis_charts.png', dpi=300, bbox_inches='tight')
        print("✅ Chart disimpan: twitter_analysis_charts.png")
        
        # Visualisasi 2: Word Cloud
        wordcloud = WordCloud(width=1600, height=800, 
                            background_color='white',
                            colormap='viridis',
                            max_words=100).generate(all_text)
        
        plt.figure(figsize=(20, 10))
        plt.imshow(wordcloud, interpolation='bilinear')
        plt.axis('off')
        plt.title('#KaburAjaDulu - Word Cloud', fontsize=20, pad=20)
        plt.savefig('twitter_wordcloud.png', dpi=300, bbox_inches='tight')
        print("✅ Word Cloud disimpan: twitter_wordcloud.png")
        
    except ImportError:
        print("⚠️ Untuk visualisasi, install: pip install matplotlib wordcloud")
    
    # ===== 9. EXPORT SUMMARY =====
    summary_file = "twitter_analysis_summary.txt"
    with open(summary_file, 'w', encoding='utf-8') as f:
        f.write("="*60 + "\n")
        f.write("RINGKASAN ANALISIS TWITTER - #KaburAjaDulu\n")
        f.write("="*60 + "\n\n")
        f.write(f"Total Tweets: {len(df)}\n")
        f.write(f"Total Users Unique: {df['Username'].nunique()}\n")
        f.write(f"Periode: {df['Date Posted'].min()} - {df['Date Posted'].max()}\n\n")
        
        f.write("Top 5 Hashtags:\n")
        for hashtag, count in hashtag_freq[:5]:
            f.write(f"  {hashtag}: {count}\n")
        
        f.write(f"\nRata-rata Engagement:\n")
        f.write(f"  Likes: {df['Likes'].mean():.2f}\n")
        f.write(f"  Retweets: {df['Retweets'].mean():.2f}\n")
        f.write(f"  Replies: {df['Replies'].mean():.2f}\n")
    
    print(f"✅ Summary disimpan: {summary_file}")
    
    print("\n" + "="*60)
    print("✨ ANALISIS SELESAI!")
    print("="*60)

except FileNotFoundError:
    print(f"❌ File '{FILE_NAME}' tidak ditemukan!")
    print("Jalankan scrap.py terlebih dahulu untuk mengumpulkan data.")
except Exception as e:
    print(f"❌ Error: {e}")
    import traceback
    traceback.print_exc()
