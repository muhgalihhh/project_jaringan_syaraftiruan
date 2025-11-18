import random
import time
# --- Konfigurasi Awal ---
# SEARCH QUERY - Bisa gunakan hashtag, keyword, atau kombinasi keduanya
# Menggunakan filter 'latest' untuk mendapatkan tweet terbaru
# Utama menggunakan x.com, sediakan fallback ke twitter.com
import urllib.parse
from datetime import datetime, timedelta, timezone
from pathlib import Path

import pandas as pd
from selenium import webdriver
from selenium.common.exceptions import NoSuchElementException, TimeoutException
from selenium.webdriver.chrome.service import Service
from selenium.webdriver.common.by import By
from selenium.webdriver.common.keys import Keys
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.support.ui import WebDriverWait

# Import session manager untuk simpan/load cookie
try:
    from session_manager import login_with_session, save_cookies
    USE_SESSION_MANAGER = True
    print("✅ Session Manager aktif - Cookie akan disimpan/di-load otomatis!")
except ImportError:
    USE_SESSION_MANAGER = False
    print("⚠️ Session Manager tidak ditemukan - Login manual setiap run")

# ============================================================
# PILIH SALAH SATU MODE PENCARIAN:
# ============================================================

# MODE 1: Hashtag saja (seperti sebelumnya)
# SEARCH_QUERY = "#KaburAjaDulu"

# MODE 2: Keyword saja (tanpa #)
# SEARCH_QUERY = "kabur aja dulu"

# MODE 3: Kombinasi Hashtag + Keyword (RECOMMENDED untuk lebih banyak data!)
# SEARCH_QUERY = "#KaburAjaDulu OR kabur OR \"kabur aja dulu\""

# MODE 4: Multiple hashtags
# SEARCH_QUERY = "#KaburAjaDulu OR #Indonesia OR #Jakarta"

# MODE 5: Keyword dengan filter bahasa
# SEARCH_QUERY = "kabur aja dulu lang:id"  # lang:id = Bahasa Indonesia

# MODE 6: Kombinasi lengkap (PALING BANYAK DATA!) - EXPANDED VERSION 🔥
# Mencakup berbagai variasi topik "kabur/resign/keluar/pindah"
SEARCH_QUERY = """
#KaburAjaDulu OR
"kabur aja dulu" OR
"kabur ajadulu" OR
"yuk kabur" OR
"keluar dari Indonesia" OR
"pindah ke luar negeri" OR
"lari dari Indonesia"
""".replace('\n', ' ').strip()

# ============================================================

# Label untuk nama file output (hapus karakter spesial)
SEARCH_LABEL = "KaburAjaDulu_Expanded_V2"  # Ubah sesuai query Anda

# FILTER WAKTU (opsional) - untuk mendapatkan lebih banyak data historis
# Format: YYYY-MM-DD
# Contoh: "since:2023-01-01 until:2023-12-31" akan mencari tweet dari tahun 2023
# Kosongkan jika ingin semua waktu
DATE_FILTER = "since:2025-03-25 until:2025-03-31"  # Contoh: "since:2024-01-01 until:2024-12-31"

# Build query dengan filter waktu jika ada
QUERY_PARTS = [SEARCH_QUERY]
if DATE_FILTER:
    QUERY_PARTS.append(DATE_FILTER)

FULL_QUERY = " ".join(QUERY_PARTS).strip()
QUERY_ENCODED = urllib.parse.quote(FULL_QUERY)

URL_PENCARIAN_X = f"https://x.com/search?q={QUERY_ENCODED}&src=typed_query&f=live"
URL_PENCARIAN_TW = f"https://twitter.com/search?q={QUERY_ENCODED}&src=typed_query&f=live"
URL_PENCARIAN = URL_PENCARIAN_X

print(f"🔍 Query yang digunakan: {FULL_QUERY}")
print(f"📊 Label output: {SEARCH_LABEL}\n")

# LOGIN MANUAL (SANGAT DIREKOMENDASIKAN)
# Twitter membatasi akses tanpa login, jadi sebaiknya login untuk hasil lebih baik
USE_MANUAL_LOGIN = True  # Set True untuk login manual, False untuk skip login
# Catatan: login kini menunggu TANPA BATAS hingga sukses (tidak memakai timeout)

# Jumlah maksimal scrolling yang akan dilakukan (sesuaikan sesuai kebutuhan dan batas Anda)
# Jika tidak ingin mengandalkan jumlah scroll tetap, gunakan TARGET_TWEETS.
# MAX_SCROLLS tetap berguna sebagai safety limit.
MAX_SCROLLS = 500
TARGET_TWEETS = 3000  # Target kasar jumlah tweet yang ingin dikumpulkan

# CATATAN PENTING: Untuk mendapatkan 10,000 tweets:
# 1. Hashtag harus populer dan punya banyak tweet
# 2. Gunakan DATE_FILTER untuk scrape data historis dalam rentang waktu berbeda
# 3. Twitter membatasi berapa jauh Anda bisa scroll (~500-2000 tweets per query)
# 4. Jika hashtag tidak populer, kombinasikan dengan scraping di waktu berbeda

# Durasi tunggu (detik) untuk memuat konten dan saat scrolling
SCROLL_PAUSE_TIME = 3  # Diperbesar untuk menghindari deteksi bot
SAVE_INTERVAL = 500  # Simpan data setiap N tweets untuk backup

data_tweets = []
scraped_tweet_ids = set() # Menggunakan set untuk menyimpan ID tweet yang sudah di-scrape (untuk deduplikasi)

# --- FUNGSI UTAMA SCRAPING ---

def initialize_driver():
    """Menginisialisasi Chrome WebDriver, menggunakan webdriver-manager."""
    try:
        from webdriver_manager.chrome import ChromeDriverManager
        service = Service(ChromeDriverManager().install())
        options = webdriver.ChromeOptions()
        # Opsional: Gunakan mode headless (tanpa GUI browser) jika di server
        # options.add_argument("--headless") 
        options.add_argument("start-maximized")
        options.add_argument("--disable-notifications")
        options.add_argument("--disable-blink-features=AutomationControlled")
        options.add_experimental_option("excludeSwitches", ["enable-automation"])
        options.add_experimental_option('useAutomationExtension', False)
        # User agent untuk menghindari deteksi bot
        options.add_argument("user-agent=Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36")
        
        driver = webdriver.Chrome(service=service, options=options)
        # Eksekusi script untuk menghilangkan jejak webdriver
        driver.execute_script("Object.defineProperty(navigator, 'webdriver', {get: () => undefined})")
        return driver
    except Exception as e:
        print(f"ERROR: Gagal menginisialisasi WebDriver. Pastikan Chrome terinstal. Detail: {e}")
        return None

def manual_login_to_twitter(driver):
    """Membuka halaman login Twitter dan menunggu user login manual tanpa batas waktu."""
    if not USE_MANUAL_LOGIN:
        print("Login manual dilewati (USE_MANUAL_LOGIN=False)")
        return False

    try:
        # ===== GUNAKAN SESSION MANAGER JIKA TERSEDIA =====
        if USE_SESSION_MANAGER:
            print("\n🔐 Menggunakan Session Manager (Cookie-based login)")
            
            # Login dengan session manager (otomatis load cookie jika ada)
            if login_with_session(driver):
                print("✅ Login berhasil!")
                return True
            else:
                print("❌ Login gagal dengan session manager")
                return False
        
        # ===== FALLBACK KE LOGIN MANUAL TRADISIONAL =====
        print("\n" + "="*60)
        print("🔐 LOGIN MANUAL KE TWITTER")
        print("="*60)
        print("Script akan membuka halaman login Twitter.")
        print("Silakan login MANUAL dengan akun Twitter Anda.")
        print("Script akan MENUNGGU hingga login sukses (tanpa batas waktu).")
        print("="*60 + "\n")

        # Buka halaman login (x.com terlebih dahulu, fallback ke twitter.com)
        try:
            driver.get("https://x.com/i/flow/login")
        except Exception:
            driver.get("https://twitter.com/i/flow/login")

        print("⏳ Menunggu Anda login...")
        print("   Langkah:")
        print("   1. Masukkan username/email Anda")
        print("   2. Klik 'Next'")
        print("   3. Masukkan password Anda")
        print("   4. Klik 'Log in'")
        print("   5. Tunggu hingga masuk ke halaman utama Twitter\n")

        # Tunggu user login (deteksi elemen yang muncul hanya ketika sudah login) TANPA BATAS WAKTU
        spinner = ["|", "/", "-", "\\"]
        i = 0
        while True:
            if is_logged_in(driver):
                print("\n✅ Login berhasil terdeteksi!")
                
                # Simpan cookie untuk next session (jika session manager tersedia)
                if USE_SESSION_MANAGER:
                    time.sleep(2)  # Tunggu cookie lengkap
                    save_cookies(driver)
                    print("💾 Cookie tersimpan untuk next run!")
                
                print("Menunggu beberapa detik untuk stabilisasi...")
                time.sleep(random.uniform(3, 5))
                return True
            # Progress indicator ringan setiap ~2 detik
            if i % 8 == 0:
                print("   ⏳ Menunggu login berhasil...")
            else:
                # cetak spinner tipis (opsional, tidak membanjiri output)
                pass
            i += 1
            time.sleep(0.25)

    except Exception as e:
        print(f"⚠️ Error saat login manual: {e}")
        return False

def is_logged_in(driver) -> bool:
    """Cek apakah user sudah login berdasarkan elemen UI yang hanya muncul setelah login."""
    try:
        WebDriverWait(driver, 3).until(
            EC.presence_of_element_located((
                By.CSS_SELECTOR,
                "[data-testid='SideNav_AccountSwitcher_Button'], a[data-testid='AppTabBar_Profile_Link'], a[href^='/home'][data-testid='AppTabBar_Home_Link']"
            ))
        )
        return True
    except TimeoutException:
        return False

def navigate_to_latest_search(driver) -> bool:
    """Buka halaman pencarian terbaru (Latest/f=live) dan verifikasi. Coba x.com lalu fallback twitter.com.

    Sukses jika:
    - URL mengandung '/search' dan 'f=live'
    - Ada elemen tweet di halaman
    """

    def url_is_latest_search(cur_url: str) -> bool:
        u = cur_url.lower()
        return ('/search' in u) and ('f=live' in u)

    def ensure_latest_tab(driver):
        try:
            # Cari tab/link yang menuju filter f=live dan klik
            live_tab = WebDriverWait(driver, 5).until(
                EC.element_to_be_clickable((By.CSS_SELECTOR, "a[role='tab'][href*='f=live'], a[href*='f=live']"))
            )
            live_tab.click()
            time.sleep(1.5)
        except Exception:
            pass

    for idx, url in enumerate([URL_PENCARIAN_X, URL_PENCARIAN_TW]):
        try:
            print(f"Membuka halaman pencarian ({'x.com' if 'x.com' in url else 'twitter.com'})...")
            driver.get(url)

            # Tunggu sampai ada tweet dan URL sudah /search (meski mungkin belum f=live)
            WebDriverWait(driver, 20).until(
                EC.presence_of_element_located((By.CSS_SELECTOR, "[data-testid='tweet']"))
            )

            # Jika belum di Latest, coba klik tab Latest (f=live)
            if not url_is_latest_search(driver.current_url):
                ensure_latest_tab(driver)

            # Verifikasi akhir: URL harus /search dan f=live serta tweet ada
            ok = url_is_latest_search(driver.current_url)
            if not ok:
                # Coba reload langsung ke URL dengan f=live (kadang-kadang perlu after-login)
                driver.get(url)
                time.sleep(1.5)
                ok = url_is_latest_search(driver.current_url)

            # Pastikan tweet terlihat
            if ok:
                WebDriverWait(driver, 10).until(
                    EC.presence_of_element_located((By.CSS_SELECTOR, "[data-testid='tweet']"))
                )
                print(f"Berhasil di halaman pencarian Latest. URL: {driver.current_url}")
                return True

        except TimeoutException:
            if idx == 0:
                print("PERINGATAN: Tweet tidak muncul, mencoba domain twitter.com...")
            else:
                print("PERINGATAN: Gagal memuat timeline pencarian.")
        except Exception as e:
            print(f"PERINGATAN: Gagal membuka {url}: {e}")

    return False

def scrape_tweets(driver):
    """Mengambil data username, teks, dan metadata lainnya dari elemen tweet yang terlihat."""
    
    # Selector stabil untuk elemen kontainer utama tweet
    TWEET_CONTAINER_SELECTOR = '[data-testid="tweet"]'
    
    # Tunggu hingga setidaknya satu elemen tweet dimuat
    try:
        WebDriverWait(driver, 15).until(
            EC.presence_of_element_located((By.CSS_SELECTOR, TWEET_CONTAINER_SELECTOR))
        )
    except TimeoutException:
        print("PERINGATAN: Timeout saat menunggu tweet pertama dimuat.")
        return

    tweets = driver.find_elements(By.CSS_SELECTOR, TWEET_CONTAINER_SELECTOR)
    
    for tweet in tweets:
        try:
            # Coba ambil ID unik tweet dari link
            tweet_link = tweet.find_element(By.CSS_SELECTOR, 'a[href*="/status/"]')
            tweet_url = tweet_link.get_attribute("href")
            tweet_id = tweet_url.split('/status/')[-1].split('?')[0] if '/status/' in tweet_url else None
            
            if not tweet_id or tweet_id in scraped_tweet_ids:
                continue  # Lewati jika sudah pernah di-scrape atau tidak valid
            
            scraped_tweet_ids.add(tweet_id)
        except (NoSuchElementException, IndexError, AttributeError):
            # Gunakan timestamp sebagai fallback ID
            tweet_id = f"unknown_{int(time.time() * 1000000)}"
            if tweet_id in scraped_tweet_ids:
                continue
            scraped_tweet_ids.add(tweet_id)

        # 1. Mengambil Username (@handle) dan Display Name
        try:
            # Dukung variasi testid: User-Names dan User-Name
            user_names_div = tweet.find_element(By.CSS_SELECTOR, '[data-testid="User-Names"], [data-testid="User-Name"]')

            # Display name: ambil span pertama yang bukan '@...'
            display_name = "N/A"
            spans = user_names_div.find_elements(By.CSS_SELECTOR, 'span')
            for sp in spans:
                txt = (sp.text or '').strip()
                if txt and not txt.startswith('@'):
                    display_name = txt
                    break

            # Username: prefer ambil dari href profil, fallback ke teks '@...'
            username = "N/A"
            try:
                candidates = user_names_div.find_elements(By.CSS_SELECTOR, 'a[href^="/"][role="link"], a[href^="https://x.com/"]')
                reserved = {"i","home","explore","notifications","messages","search","compose","settings","hashtag"}
                for a in candidates:
                    href = a.get_attribute('href')
                    if not href:
                        continue
                    path = href
                    if '://' in href:
                        try:
                            from urllib.parse import urlparse
                            path = urlparse(href).path
                        except Exception:
                            path = href
                    seg = (path or '').lstrip('/').split('/')[0]
                    if seg and seg.lower() not in reserved:
                        username = '@' + seg
                        break
                if username == "N/A":
                    # fallback: cari span yang berawalan '@'
                    for sp in spans:
                        t2 = (sp.text or '').strip()
                        if t2.startswith('@') and len(t2) > 1:
                            username = t2
                            break
            except Exception:
                # fallback paling akhir
                for sp in spans:
                    t2 = (sp.text or '').strip()
                    if t2.startswith('@') and len(t2) > 1:
                        username = t2
                        break

        except NoSuchElementException:
            display_name = "N/A"
            username = "N/A"

        # 2. Mengambil Teks Tweet
        try:
            text_element = tweet.find_element(By.CSS_SELECTOR, '[data-testid="tweetText"]')
            text = text_element.text.replace('\n', ' ').strip()
        except NoSuchElementException:
            text = ""
            
        # 3. Mengambil Timestamp/Tanggal
        try:
            time_element = tweet.find_element(By.TAG_NAME, 'time')
            timestamp = time_element.get_attribute('datetime')
            # Konversi dari UTC ke WIB (UTC+7)
            dt_utc = datetime.fromisoformat(timestamp.replace('Z', '+00:00'))
            dt_wib = dt_utc.astimezone(timezone(timedelta(hours=7)))
            date_posted = dt_wib.strftime('%Y-%m-%d %H:%M:%S')
        except (NoSuchElementException, ValueError, AttributeError):
            date_posted = "N/A"
        
        # 4. Mengambil Metrik Engagement (Replies, Retweets, Likes, Views)
        try:
            # Replies
            reply_element = tweet.find_element(By.CSS_SELECTOR, '[data-testid="reply"]')
            replies = reply_element.get_attribute('aria-label')
            replies_count = extract_number(replies) if replies else 0
        except NoSuchElementException:
            replies_count = 0
            
        try:
            # Retweets
            retweet_element = tweet.find_element(By.CSS_SELECTOR, '[data-testid="retweet"]')
            retweets = retweet_element.get_attribute('aria-label')
            retweets_count = extract_number(retweets) if retweets else 0
        except NoSuchElementException:
            retweets_count = 0
            
        try:
            # Likes
            like_element = tweet.find_element(By.CSS_SELECTOR, '[data-testid="like"]')
            likes = like_element.get_attribute('aria-label')
            likes_count = extract_number(likes) if likes else 0
        except NoSuchElementException:
            likes_count = 0
            
        try:
            # Views (Analytics/Bookmark)
            analytics_element = tweet.find_element(By.CSS_SELECTOR, '[href*="/analytics"]')
            views = analytics_element.get_attribute('aria-label')
            views_count = extract_number(views) if views else 0
        except NoSuchElementException:
            views_count = 0
        
        # 5. Cek apakah tweet berisi media (foto/video)
        has_media = False
        media_type = "None"
        try:
            # Cek foto
            if tweet.find_elements(By.CSS_SELECTOR, '[data-testid="tweetPhoto"]'):
                has_media = True
                media_type = "Photo"
            # Cek video
            elif tweet.find_elements(By.CSS_SELECTOR, '[data-testid="videoPlayer"]'):
                has_media = True
                media_type = "Video"
        except:
            pass
        
        # 6. Cek apakah Verified user
        is_verified = False
        try:
            verified_badge = tweet.find_elements(By.CSS_SELECTOR, '[data-testid="icon-verified"]')
            if verified_badge:
                is_verified = True
        except:
            pass
        
        # Simpan semua data
        data_tweets.append({
            'Tweet ID': tweet_id,
            'Username': username,
            'Display Name': display_name,
            'Tweet Text': text,
            'Date Posted': date_posted,
            'Replies': replies_count,
            'Retweets': retweets_count,
            'Likes': likes_count,
            'Views': views_count,
            'Has Media': has_media,
            'Media Type': media_type,
            'Is Verified': is_verified,
            'Tweet URL': tweet_url if 'tweet_url' in locals() else "N/A"
        })

        # Jika kita sudah mencapai target kasar, kita bisa berhenti lebih awal
        if TARGET_TWEETS and len(scraped_tweet_ids) >= TARGET_TWEETS:
            return

def extract_number(text):
    """Ekstrak angka dari string aria-label (contoh: '5 replies' -> 5)"""
    import re
    if not text:
        return 0
    # Cari angka dalam teks
    numbers = re.findall(r'\d+', text.replace(',', ''))
    return int(numbers[0]) if numbers else 0

def save_data_to_csv(filename_prefix="twitter"):
    """Simpan data tweets ke CSV (untuk backup berkala)"""
    if not data_tweets:
        return
    
    df = pd.DataFrame(data_tweets)
    initial_count = len(df)
    df.drop_duplicates(subset=['Tweet ID'], inplace=True)
    
    file_name = f"{filename_prefix}__{SEARCH_LABEL}__scraped_data.csv"
    df.to_csv(file_name, index=False, encoding='utf-8-sig')
    
    print(f"💾 Checkpoint: {len(df)} tweet unik disimpan ke {file_name}")
    return len(df)


# --- EKSEKUSI PROGRAM ---
if __name__ == "__main__":
    driver = initialize_driver()
    if driver:
        print(f"Mulai scraping dengan query: {FULL_QUERY}")
        print(f"Target URL: {URL_PENCARIAN}\n")
        
        try:
            # Login manual jika diaktifkan
            logged_in_ok = True
            if USE_MANUAL_LOGIN:
                logged_in_ok = manual_login_to_twitter(driver)
                time.sleep(random.uniform(2, 4))

            if not logged_in_ok:
                raise Exception("Login tidak terdeteksi, hentikan scraping untuk menghindari redirect ke halaman login.")

            # Buka halaman pencarian terbaru dengan verifikasi konten
            if not navigate_to_latest_search(driver):
                raise Exception("Gagal membuka halaman pencarian terbaru.")
            
            last_height = driver.execute_script("return document.body.scrollHeight")
            scroll_count = 0
            no_change_count = 0  # Counter untuk mendeteksi jika tidak ada perubahan
            last_save_count = 0  # Track kapan terakhir save

            while scroll_count < MAX_SCROLLS:
                print(f"--> Scroll ke-{scroll_count + 1}/{MAX_SCROLLS} ({len(data_tweets)} tweet terkumpul)...")
                
                # 1. Scraping data dari halaman yang terlihat
                scrape_tweets(driver)
                
                # 2. Cek apakah sudah mencapai target
                if TARGET_TWEETS and len(scraped_tweet_ids) >= TARGET_TWEETS:
                    print(f"🎯 Target {TARGET_TWEETS} tweets tercapai!")
                    break
                
                # 3. Save berkala setiap SAVE_INTERVAL tweets
                if len(data_tweets) - last_save_count >= SAVE_INTERVAL:
                    save_data_to_csv()
                    last_save_count = len(data_tweets)

                # 4. Lakukan scrolling ke bawah dengan variasi kecepatan
                # Simulasi scroll manusia (lebih natural)
                for _ in range(3):
                    driver.execute_script("window.scrollBy(0, window.innerHeight/3);")
                    time.sleep(random.uniform(0.3, 0.7))
                
                driver.execute_script("window.scrollTo(0, document.body.scrollHeight);")
                
                # Tambahkan delay lebih panjang setiap 10 scroll untuk menghindari rate limit
                if scroll_count > 0 and scroll_count % 10 == 0:
                    extra_delay = random.uniform(5, 10)
                    print(f"⏸️  Pause {extra_delay:.1f} detik untuk menghindari rate limit...")
                    time.sleep(extra_delay)
                else:
                    time.sleep(SCROLL_PAUSE_TIME + random.uniform(0, 2))
                
                # 5. Hitung tinggi baru setelah scrolling
                new_height = driver.execute_script("return document.body.scrollHeight")
                
                # Hentikan jika tidak ada lagi konten yang dimuat
                if new_height == last_height:
                    no_change_count += 1
                    print(f"⚠️ Tidak ada konten baru ({no_change_count}/3)")
                    if no_change_count >= 3:
                        print("Tidak ada lagi konten yang dimuat setelah 3x percobaan.")
                        print("💡 TIPS: Jika ingin lebih banyak data, coba:")
                        print("   1. Gunakan DATE_FILTER untuk scrape rentang waktu berbeda")
                        print("   2. Gunakan hashtag yang lebih populer")
                        print("   3. Gabungkan beberapa hasil scraping dari waktu berbeda")
                        break
                else:
                    no_change_count = 0  # Reset counter
                    
                last_height = new_height
                scroll_count += 1
                
            # Pastikan mengambil data terakhir setelah loop berhenti
            print("\nMengambil data terakhir...")
            scrape_tweets(driver)
            print("✅ Selesai scraping.")
            
            # Simpan hasil
            if data_tweets:
                final_count = save_data_to_csv()
                
                df = pd.DataFrame(data_tweets)
                df.drop_duplicates(subset=['Tweet ID'], inplace=True)
                
                print(f"\n{'='*60}")
                print(f"✅ SCRAPING SELESAI!")
                print(f"{'='*60}")
                print(f"📊 Total tweet yang di-scrape: {len(data_tweets)}")
                print(f"📊 Tweet unik (setelah deduplikasi): {len(df)}")
                print(f"💾 Data disimpan ke: twitter__{SEARCH_LABEL}__scraped_data.csv")
                
                if len(df) < TARGET_TWEETS:
                    print(f"\n⚠️  PERHATIAN: Target {TARGET_TWEETS} belum tercapai (hanya {len(df)} tweets)")
                    print(f"    Kemungkinan penyebab:")
                    print(f"    1. Query '{FULL_QUERY}' tidak memiliki cukup banyak tweet")
                    print(f"    2. Twitter membatasi jumlah tweet yang bisa di-scroll")
                    print(f"    3. Rate limiting dari Twitter")
                    print(f"\n💡 SOLUSI untuk mendapatkan lebih banyak data:")
                    print(f"    1. Edit DATE_FILTER di kode untuk scrape rentang waktu berbeda:")
                    print(f"       Contoh: DATE_FILTER = 'since:2024-01-01 until:2024-06-30'")
                    print(f"    2. Jalankan script beberapa kali dengan filter waktu berbeda")
                    print(f"    3. Gabungkan hasil dari beberapa scraping")
                    print(f"    4. Gunakan query yang lebih luas (kombinasi hashtag + keyword)")
                    print(f"    5. Contoh: SEARCH_QUERY = '#KaburAjaDulu OR kabur OR \"kabur aja dulu\"'\n")
                
                print(f"\n📋 Kolom yang disimpan:")
                for col in df.columns:
                    print(f"   - {col}")
                print(f"{'='*60}\n")
                
                # Tampilkan preview data
                print("Preview 5 tweet pertama:")
                print(df[['Username', 'Tweet Text', 'Likes', 'Retweets']].head())
                
            else:
                print("\n❌ Tidak ada data yang berhasil di-scrape.")
                print("Kemungkinan penyebab:")
                print("1. Twitter memerlukan login - set USE_MANUAL_LOGIN=True")
                print("2. Selector berubah - Twitter sering update struktur HTML")
                print("3. Rate limiting - terlalu banyak request")
                print("4. Query/keyword tidak ada tweet atau typo")
                print("5. Coba gunakan query yang lebih luas (kombinasi keyword)")

        except Exception as e:
            print(f"\n❌ Terjadi error saat eksekusi: {e}")
            import traceback
            traceback.print_exc()

        finally:
            print("\nMenutup browser...")
            driver.quit()
            print("Browser ditutup.")
    else:
        print("❌ Gagal menginisialisasi driver. Program dihentikan.")

