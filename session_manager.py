"""
🔐 SESSION MANAGER - Simpan & Load Cookie Twitter

Fitur:
- Simpan cookie setelah login pertama
- Load cookie otomatis di session berikutnya
- Tidak perlu login manual berulang kali
- Support batch scraping tanpa login terus-menerus

Cara Pakai:
1. Login manual di run pertama
2. Cookie akan tersimpan di file 'twitter_session.pkl'
3. Run berikutnya akan load cookie otomatis
4. Tidak perlu login lagi!
"""

import pickle
import time
from pathlib import Path

from selenium import webdriver
from selenium.webdriver.chrome.service import Service
from selenium.webdriver.common.by import By
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.support.ui import WebDriverWait
from webdriver_manager.chrome import ChromeDriverManager

# File untuk menyimpan cookie
COOKIE_FILE = "twitter_session.pkl"

def save_cookies(driver, filepath=COOKIE_FILE):
    """
    Simpan cookie browser ke file
    
    Args:
        driver: Selenium WebDriver instance
        filepath: Path file untuk menyimpan cookie
    """
    try:
        cookies = driver.get_cookies()
        with open(filepath, 'wb') as f:
            pickle.dump(cookies, f)
        print(f"✅ Cookie tersimpan ke: {filepath}")
        return True
    except Exception as e:
        print(f"❌ Error menyimpan cookie: {e}")
        return False

def load_cookies(driver, filepath=COOKIE_FILE):
    """
    Load cookie dari file ke browser
    
    Args:
        driver: Selenium WebDriver instance
        filepath: Path file cookie
    
    Returns:
        bool: True jika berhasil load cookie
    """
    try:
        if not Path(filepath).exists():
            print(f"⚠️ File cookie tidak ditemukan: {filepath}")
            return False
        
        # Harus buka Twitter dulu sebelum load cookie
        driver.get("https://x.com")
        time.sleep(2)
        
        # Load cookie dari file
        with open(filepath, 'rb') as f:
            cookies = pickle.load(f)
        
        # Add cookie ke browser
        for cookie in cookies:
            try:
                driver.add_cookie(cookie)
            except Exception as e:
                # Skip cookie yang invalid (misal domain tidak match)
                pass
        
        print(f"✅ Cookie berhasil di-load dari: {filepath}")
        return True
        
    except Exception as e:
        print(f"❌ Error loading cookie: {e}")
        return False

def is_logged_in(driver, timeout=5):
    """
    Cek apakah user sudah login
    
    Args:
        driver: Selenium WebDriver instance
        timeout: Timeout untuk check (detik)
    
    Returns:
        bool: True jika sudah login
    """
    try:
        # Cek elemen yang hanya muncul saat login
        # Misal: tombol "Post" atau avatar profile
        WebDriverWait(driver, timeout).until(
            EC.presence_of_element_located((By.CSS_SELECTOR, "[data-testid='SideNav_NewTweet_Button'], [data-testid='AppTabBar_Profile_Link']"))
        )
        return True
    except:
        return False

def login_with_session(driver, force_manual_login=False):
    """
    Login ke Twitter dengan cookie (jika ada) atau manual
    
    Args:
        driver: Selenium WebDriver instance
        force_manual_login: Paksa login manual meskipun ada cookie
    
    Returns:
        bool: True jika login berhasil
    """
    
    # Jika ada cookie dan tidak force manual login
    if not force_manual_login and Path(COOKIE_FILE).exists():
        print("🔐 Mencoba login dengan cookie tersimpan...")
        
        # Load cookie
        if load_cookies(driver):
            # Refresh halaman untuk apply cookie
            driver.refresh()
            time.sleep(3)
            
            # Cek apakah berhasil login
            if is_logged_in(driver):
                print("✅ Login berhasil menggunakan cookie!")
                return True
            else:
                print("⚠️ Cookie expired atau invalid, perlu login manual...")
    
    # Jika tidak ada cookie atau cookie gagal, login manual
    print("\n" + "="*60)
    print("🔑 LOGIN MANUAL DIPERLUKAN")
    print("="*60)
    
    try:
        # Buka halaman login
        driver.get("https://x.com/i/flow/login")
        time.sleep(2)
        
        print("\n⏳ Silakan login secara manual di browser...")
        print("   Langkah:")
        print("   1. Masukkan username/email Anda")
        print("   2. Klik 'Next'")
        print("   3. Masukkan password Anda")
        print("   4. Klik 'Log in'")
        print("   5. Tunggu hingga masuk ke halaman utama Twitter")
        print("\n💾 Cookie akan disimpan otomatis setelah login berhasil!\n")
        
        # Tunggu user login (infinite loop until login success)
        while True:
            if is_logged_in(driver):
                print("\n✅ Login berhasil terdeteksi!")
                
                # Simpan cookie untuk next session
                time.sleep(2)  # Tunggu sebentar agar cookie lengkap
                if save_cookies(driver):
                    print("💾 Cookie tersimpan! Next run tidak perlu login lagi.")
                
                return True
            
            time.sleep(1)  # Check setiap 1 detik
            
    except Exception as e:
        print(f"❌ Error saat login: {e}")
        return False

def create_driver_with_session():
    """
    Buat WebDriver dengan cookie session support
    
    Returns:
        WebDriver: Chrome WebDriver instance dengan session
    """
    print("🚀 Memulai browser...")
    
    # Setup Chrome options
    options = webdriver.ChromeOptions()
    
    # Opsional: disable automation flags
    options.add_experimental_option("excludeSwitches", ["enable-automation"])
    options.add_experimental_option('useAutomationExtension', False)
    options.add_argument("--disable-blink-features=AutomationControlled")
    
    # User agent (opsional, untuk bypass detection)
    options.add_argument("user-agent=Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36")
    
    # Buat driver
    service = Service(ChromeDriverManager().install())
    driver = webdriver.Chrome(service=service, options=options)
    driver.maximize_window()
    
    print("✅ Browser siap!")
    return driver

def test_session_manager():
    """
    Test function untuk session manager
    """
    print("\n" + "="*60)
    print("🧪 TEST SESSION MANAGER")
    print("="*60 + "\n")
    
    # Buat driver
    driver = create_driver_with_session()
    
    try:
        # Login (dengan cookie jika ada)
        if login_with_session(driver):
            print("\n✅ Login berhasil!")
            
            # Navigate ke search page sebagai test
            print("\n🔍 Test: Membuka halaman search...")
            driver.get("https://x.com/search?q=%23KaburAjaDulu&src=typed_query&f=live")
            time.sleep(5)
            
            print("\n✅ Test berhasil! Browser akan ditutup dalam 10 detik...")
            print("💡 Cookie sudah tersimpan, next run tidak perlu login lagi!")
            time.sleep(10)
        else:
            print("\n❌ Login gagal!")
    
    finally:
        driver.quit()
        print("\n✅ Browser ditutup")

# ==================== CONTOH PENGGUNAAN ====================

if __name__ == "__main__":
    # Jalankan test
    test_session_manager()
    
    print("\n" + "="*60)
    print("📝 CARA PAKAI DI SCRIPT LAIN:")
    print("="*60)
    print("""
from session_manager import create_driver_with_session, login_with_session

# Buat driver
driver = create_driver_with_session()

# Login (otomatis pakai cookie jika ada)
if login_with_session(driver):
    print("Login berhasil!")
    
    # Lakukan scraping...
    # ...
    
    driver.quit()
""")
