import asyncio
import time
import random
import os
import warnings
from flask import Flask, request, jsonify
import whois  
from urllib.parse import urlparse  
from datetime import datetime 
import pytz
import parse
import joblib
import requests
import socket
import ipaddress
import geocoder
import redis
import json

# Suppress scikit-learn warnings
try:
    from sklearn.exceptions import InconsistentVersionWarning
    warnings.filterwarnings("ignore", category=InconsistentVersionWarning)
except ImportError:
    pass
warnings.filterwarnings("ignore", message="X does not have valid feature names")

PHISHTANK_URL = "http://data.phishtank.com/data/online-valid.json"
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
PHISHTANK_FILE = os.path.join(BASE_DIR, "online-valid.json")
MODEL_FILE = os.path.join(BASE_DIR, "phishing_model.joblib")
GOV_WHITELIST_FILE = os.path.join(BASE_DIR, "gov_whitelist.json")
phishtank_cache = set()
gov_whitelist = []

def load_gov_whitelist():
    global gov_whitelist
    if os.path.exists(GOV_WHITELIST_FILE):
        try:
            with open(GOV_WHITELIST_FILE, 'r', encoding='utf-8') as f:
                gov_whitelist = json.load(f)
            print(f"Loaded {len(gov_whitelist)} government domains.")
        except Exception as e:
            print(f"Error loading Gov Whitelist: {e}")
    else:
        print("Gov Whitelist file not found.")

def load_phishtank_db():
    global phishtank_cache
    
    # Check if file exists and get its modification time
    needs_download = True
    if os.path.exists(PHISHTANK_FILE):
        file_mtime = os.path.getmtime(PHISHTANK_FILE)
        file_age_seconds = time.time() - file_mtime
        # If file is less than 24 hours old, skip download
        if file_age_seconds < 86400:  # 86400 seconds = 24 hours
            needs_download = False
    
    if needs_download:
        print("Downloading PhishTank DB...")
        headers = {'User-Agent': 'phishtank/townpass2025-url-risk-analyzer'}
        try:
            response = requests.get(PHISHTANK_URL, headers=headers)
            response.raise_for_status()
            with open(PHISHTANK_FILE, 'wb') as f:
                f.write(response.content)
            print("Download complete.")
        except Exception as e:
            print(f"Failed to download PhishTank DB: {e}")
            return

    print("Loading PhishTank DB...")
    try:
        with open(PHISHTANK_FILE, 'r', encoding='utf-8') as f:
            data = json.load(f)
            phishtank_cache = {entry['url'] for entry in data}
            print(f"Loaded {len(phishtank_cache)} URLs from PhishTank DB.")
    except Exception as e:
        print(f"Error loading PhishTank DB: {e}")

# Load DB on startup
load_phishtank_db()
load_gov_whitelist()

async def check_phishtank(url: str) -> dict:
    """Checks if the URL is in the local PhishTank database."""
    if url in phishtank_cache:
        return {"phishtank": "unsafe"}
    else:
        return {"phishtank": "safe"}

app = Flask(__name__)

# Configuration from Environment Variables
REDIS_HOST = os.getenv('REDIS_HOST', 'localhost')
REDIS_PORT = int(os.getenv('REDIS_PORT', 6379))

r = redis.Redis(host=REDIS_HOST, port=REDIS_PORT, db=0)
# --- Your Test Functions ---
# These are async functions. We use asyncio.sleep to simulate
# a network call (like to an external API or a database).

async def check_phishing_db(url: str) -> dict:
    """Simulates checking a URL against a phishing database."""
    print(f"START: check_phishing_db for {url}")
    # Simulate network delay
    await asyncio.sleep(random.uniform(0.5, 1.5))
    
    is_fraud = "example.com" in url # Simple mock logic
    print(f"END: check_phishing_db for {url}")
    
    return {
        "test_name": "phishing_database",
        "test_result": "URL found in DB" if is_fraud else "URL clear",
        "is_fraud": is_fraud
    }

async def analyze_content_keywords(url: str) -> dict:
    """Simulates downloading and scanning page content for keywords."""
    print(f"START: analyze_content_keywords for {url}")
    # Simulate network delay for download + analysis
    await asyncio.sleep(random.uniform(1.0, 2.0))
    
    is_fraud = "bad-stuff.com" in url # Simple mock logic
    print(f"END: analyze_content_keywords for {url}")
    
    return {
        "test_name": "content_analysis",
        "test_result": "Fraudulent keywords found",
        "is_fraud": is_fraud
    }

def _get_whois_data(domain: str) -> dict:
    """
    This is a BLOCKING function that runs the WHOIS query.
    We will run this in a thread to not block the async app.
    """
    try:
        # This one call gets all the data we need
        print(f"Performing WHOIS lookup for {domain}")
        w = whois.whois(domain)
        print(w)
        # Handle empty results (some domains don't return data)
        if not w.creation_date:
            return {"country": None, "creation_date": None, "error": "No WHOIS data found"}

        # Data can be a list or a single value, so we normalize it
        creation_date = w.creation_date
        if isinstance(creation_date, list):
            creation_date = creation_date[0]  # Get the first (oldest) date

        country = w.country
        if isinstance(country, list):
            country = country[0]  # Get the first listed country

        return {"country": country, "creation_date": creation_date, "error": None}
    
    except Exception as e:
        # Catch errors like 'domain not found' or network issues
        return {"country": None, "creation_date": None, "error": str(e)}

def check_domain_info(domain: str) -> dict:
    """
    Checks domain registration date (age) and country via WHOIS.
    """
    print(f"START: check_domain_info for {domain}")
    
    try:
        if not domain:
            raise ValueError("Invalid domain")
        
        # Remove 'www.' if present
        if domain.startswith('www.'):
            domain = domain[4:]
    except Exception as e:
        return {
            "test_result": f"Invalid Domain format: {e}",
            "is_fraud": True,
            "is_gov": False,
            "is_edu": False
        }

    # 2. Run the blocking WHOIS query in a separate thread
    # This is the correct way to do this in asyncio
    whois_data = _get_whois_data(domain)
    print(whois_data)
    
    # Government Domain Whitelist
    is_gov = any(domain.endswith(suffix) for suffix in gov_whitelist)
        
    is_edu = False
    if domain.endswith("edu.tw"):
        is_edu = True

    print(f"END: check_domain_info for {domain}")
    
    # 3. Handle errors from the WHOIS lookup
    if whois_data["error"]:
        if is_gov or is_edu:
            is_fraud = False
        else:
            is_fraud = True
        return {
            "test_result": f"WHOIS error: {whois_data['error']}",
            "is_fraud": is_fraud,
            "is_gov": is_gov,
            "is_edu": is_edu
        }

    # 4. Format the result and determine fraud status
    is_fraud = False
    result_parts = []
    
    if whois_data["country"]:
        result_parts.append(f"Country: {whois_data['country']}")
    
    if whois_data["creation_date"]:
        creation_date = whois_data["creation_date"]
        now = datetime.now()
        now = now.replace(tzinfo=pytz.timezone('UTC'))
        domain_age_days = (now - creation_date).days
        
        result_parts.append(f"Created: {creation_date.strftime('%Y-%m-%d')} ({domain_age_days} days old)")
        
        # **Fraud Logic: Mark as fraud if domain is less than 90 days old**
        if domain_age_days < 180:
            is_fraud = True
    else:
        # No creation date is a red flag
        is_fraud = True
        result_parts.append("No creation date found.")

    return {
        "test_result": {
            "Country": whois_data['country'],
            "Created": whois_data['creation_date'].strftime('%Y-%m-%d'),
            "Domain_age": domain_age_days/30
        },
        "is_fraud": is_fraud,
        "is_gov": is_gov,
        "is_edu": is_edu
    }

async def ml_testing(sample):
    model = joblib.load(MODEL_FILE)
    # sample = [[1, 0, 1, -1, 1, -1, 0, 1, 1, -1, ...], ...]  # 多筆測資
    y_probe = model.predict_proba(sample)   # y_probe = [[probe_of_-1, probe_of_1], ...]
    y_pred = model.predict(sample)          # y_pred  = [pred, ...]
    return y_probe

async def ip_location_testing(hostname):
    try:
        if not hostname:
            return None, None
        ip_address = socket.gethostbyname(hostname)
        g_ip = geocoder.ip(ip_address)
        return g_ip.country, ip_address
    except Exception as e:
        print(f"IP Location Error: {e}")
        return None, None

def is_redis_connected(r: redis.Redis) -> bool:
    try:
        return r.ping()
    except redis.ConnectionError:
        return False
    
def fetch_cache(url):
    # 1️⃣ 先查 Redis cache
    if is_redis_connected(r) == False:
        return None
    cached = r.get(url)
    if cached:
        print("使用快取資料")
        return json.loads(cached)
    else:
        return None
    
def save_cache(key, value):
    if not is_redis_connected(r):
        return False
    try:
        # 設定快取有效期限 (例如 1 小時)
        r.setex(key, 3600, json.dumps(value))
        return True
    except Exception as e:
        print(f"Redis save error: {e}")
        return False

# --- The API Endpoint ---

@app.route('/', methods=['POST'])
async def test_url():
    """
    Receives a URL, runs all fraud tests in parallel,
    and returns a list of results.
    """
    data = request.get_json()

    if not data or 'url' not in data:
        return jsonify({"error": "Missing 'url' in request body"}), 400
    url_to_test = data['url']

    print(f'check cache for {url_to_test}')
    results = fetch_cache(url_to_test)
    if results == None:
        print('cache not found')
    else:
        print('cache found')
        return (results), 200
    
    print(f"--- Firing tests for {url_to_test} ---")
    results = []
    start_time = time.time()

    phishtank_result = await check_phishtank(url_to_test)
    results.append(phishtank_result)

    features = parse.extract_features(url_to_test)
    ml_result = await ml_testing([features])
    if ml_result[0][0] >= 0.5:
        results.append({"MLtest":"unsafe"})
    else:
        results.append({"MLtest":"safe"})

    # Extract hostname once for both check_domain_info and ip_location_testing
    try:
        parsed_url = urlparse(url_to_test)
        hostname = parsed_url.hostname
    except Exception:
        hostname = None

    if hostname:
        info_result = check_domain_info(hostname)
        results.append(info_result)

        server_country, ip_address = await ip_location_testing(hostname)
        if ip_address:
            results.append({"ServerLocation": server_country})
        else:
            results.append({"ServerLocation": "fail to get an ip"})
    else:
        results.append({"test_result": "Invalid URL", "is_fraud": True})
        results.append({"ServerLocation": "fail to get an ip"})

    
    
    # results = await asyncio.gather(*tasks)
    
    end_time = time.time()
    print(f"--- All tests completed in {end_time - start_time:.2f} seconds ---")

    if save_cache(url_to_test, results) == False:
        print('save cache failed')
    else:
        print('save cache success')

    return (results), 200

if __name__ == '__main__':
    port = int(os.environ.get("PORT", 8001))
    app.run(host='0.0.0.0', port=port, debug=True)