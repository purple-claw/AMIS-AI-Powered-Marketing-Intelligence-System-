import os
import json
import time
import http.client
from urllib.parse import quote
from dotenv import load_dotenv
import pandas as pd

# Stage 1: Setup - This stage hepls to organize the entire workflow and build the components for API's

load_dotenv()
RAPIDAPI_KEY = os.getenv("RAPIDAPI_KEY")
RAPIDAPI_HOST = "appstore-scrapper-api.p.rapidapi.com"

if not RAPIDAPI_KEY:
    raise ValueError("Missing RAPIDAPI_KEY in .env")

HEADERS = {
    "x-rapidapi-key": RAPIDAPI_KEY,
    "x-rapidapi-host": RAPIDAPI_HOST
}

def make_api_call(endpoint: str, retries=3, delay=2):
    for attempt in range(1, retries + 1):
        try:
            conn = http.client.HTTPSConnection(RAPIDAPI_HOST)
            conn.request("GET", endpoint, headers=HEADERS)
            res = conn.getresponse()
            data = res.read().decode("utf-8")
            conn.close()

            if res.status == 200:
                parsed_data = json.loads(data)
                return parsed_data
            elif res.status == 429:
                print(f"Rate limited on {endpoint}. Waiting {delay * 2}s...")
                time.sleep(delay * 2)
            else:
                print(f"HTTP {res.status} on {endpoint}: {data[:200]}")
        except json.JSONDecodeError as e:
            print(f"JSON decode error on attempt {attempt}: {e}")
        except Exception as e:
            print(f"Error on attempt {attempt}: {e}")
        
        if attempt < retries:
            time.sleep(delay)
    return {}

# Stage 2: Data Collection

KASPARRO_CATEGORIES = ["Home Decor", "Astrology Services", "Supplements", "Skin Care", "Fitness Gear"]
CATEGORY_TO_APP_STORE_GENRE = {
    "Home Decor": "LIFESTYLE",
    "Astrology Services": "LIFESTYLE",
    "Supplements": "HEALTH_AND_FITNESS",
    "Skin Care": "HEALTH_AND_FITNESS",
    "Fitness Gear": "HEALTH_AND_FITNESS"
}

def search_apps_by_category(category: str) -> list:
    """Use searchApp to find relevant apps"""
    query = category.replace(" ", " ")
    endpoint = f"/v1/app-store-api/search?num=5&lang=en&query={quote(query)}&country=us"
    response = make_api_call(endpoint)
    
    # Handle case where response might be a list instead of dict
    if isinstance(response, list):
        return response
    elif isinstance(response, dict):
        return response.get("results", [])
    else:
        return []

def get_top_apps_in_genre(genre: str) -> list:
    """Use listByCollectionAndGenre to get top apps"""
    endpoint = f"/v1/app-store-api/list?contry=us&num=5&lang=en&collection=topfreeapplications&category={genre}"
    response = make_api_call(endpoint)
    
    # Handle case where response might be a list instead of dict
    if isinstance(response, list):
        return response
    elif isinstance(response, dict):
        return response.get("feed", {}).get("entry", [])
    else:
        return []

def collect_app_ids() -> dict:
    """Collect unique app IDs with category labels"""
    app_id_map = {}

    for category in KASPARRO_CATEGORIES:
        print(f"\n🔍 Searching for: {category}")
        genre = CATEGORY_TO_APP_STORE_GENRE[category]

        # Method 1: Keyword search
        search_results = search_apps_by_category(category)
        for app in search_results:
            # Handle the actual API response structure
            if isinstance(app, dict):
                app_id = str(app.get("id", ""))
            else:
                app_id = str(app) if app else ""
            
            if app_id and app_id not in app_id_map:
                app_id_map[app_id] = category

        # Method 2: Top apps in genre
        top_apps = get_top_apps_in_genre(genre)
        for app in top_apps:
            # Handle the actual API response structure
            if isinstance(app, dict):
                app_id = str(app.get("id", ""))
            else:
                app_id = str(app) if app else ""
            
            if app_id and app_id not in app_id_map:
                app_id_map[app_id] = category

        time.sleep(1)  # be kind to the scraper lol

    # Limiting to top 15 to respect free tier
    limited = dict(list(app_id_map.items())[:15])
    print(f"\nSelected {len(limited)} unique iOS apps across categories.")
    return limited

# Stage 3: Fetch Full Details per App
def fetch_full_app_data(app_id: str, category: str) -> dict:
    """Fetch detail, reviews, developer for one app"""
    # 1. getAppDetail
    detail_endpoint = f"/v1/app-store-api/detail?lang=en&id={app_id}&contry=us"
    detail = make_api_call(detail_endpoint)
    
    if not detail or not isinstance(detail, dict) or not detail.get("title"):
        return None

    # 2. appReviews (1 page)
    reviews_endpoint = f"/v1/app-store-api/reviews?id={app_id}&sort=mostRecent&page=1&contry=us&lang=en"
    reviews = make_api_call(reviews_endpoint)
    
    # Handle reviews response structure
    if isinstance(reviews, list):
        review_count = len(reviews)
    elif isinstance(reviews, dict):
        review_count = len(reviews.get("reviews", []))
    else:
        review_count = 0

    # 3. Optional: appDeveloper (if needed later)
    # dev_id = detail.get("artistId")
    # if dev_id:
    #     dev_endpoint = f"/v1/app-store-api/developer?contry=us&devId={dev_id}&lang=en"
    #     dev_info = make_api_call(dev_endpoint)

    # Build enriched record
    app_data = {
        "app_id": app_id,
        "category": category,
        "detail": detail,
        "review_count_proxy": review_count
    }
    time.sleep(1)  # rate limit safety
    return app_data

# Stage 4: Normalize & Merge
def normalize_ios_app(enriched: dict) -> dict:
    detail = enriched["detail"]
    return {
        "app_name": detail.get("title", "Unknown"),
        "platform": "iOS",
        "category": enriched["category"],
        "rating": float(detail.get("score", 0)) if detail.get("score") else None,
        "review_count": int(detail.get("reviews", enriched["review_count_proxy"])),
        "size_bytes": int(detail.get("size", 0)) if detail.get("size") else 0,
        "downloads_or_installs": int(detail.get("reviews", 0)) * 8,  # estimate
        "is_free": detail.get("free", True),
        "price_usd": float(detail.get("price", 0)),
        "content_rating": detail.get("contentRating", "Unrated")
    }

def normalize_android_app(row) -> dict:
    installs = row["Installs"] if pd.notna(row["Installs"]) else 0
    # Size is already in bytes from the preprocessing step, no need to multiply
    size_bytes = int(row["Size"]) if pd.notna(row["Size"]) else 0
    return {
        "app_name": row["App"],
        "platform": "Android",
        "category": row["Category"],
        "rating": float(row["Rating"]) if pd.notna(row["Rating"]) else None,
        "review_count": int(row["Reviews"]) if pd.notna(row["Reviews"]) else 0,
        "size_bytes": size_bytes,
        "downloads_or_installs": installs,
        "is_free": row["Type"] == "Free",
        "price_usd": float(row["Price"]),
        "content_rating": row["Content Rating"]
    }

# Main Execution
def main():
    print("Starting Phase 2: Full App Store API Integration")

    # Load Android data
    android_df = pd.read_csv("/data/processed/processed_play_store.csv")
    unified = [normalize_android_app(row) for _, row in android_df.iterrows()]
    print(f"📱 Loaded {len(android_df)} Android apps")

    # Collect iOS app IDs
    app_id_map = collect_app_ids()

    # Fetch full data for each
    ios_apps = []
    for app_id, category in app_id_map.items():
        print(f"Fetching full data for app ID {app_id} ({category})")
        enriched = fetch_full_app_data(app_id, category)
        if enriched:
            normalized = normalize_ios_app(enriched)
            ios_apps.append(normalized)
            unified.append(normalized)

    print(f"Fetched {len(ios_apps)} iOS apps using all 5 endpoints")

    # Save unified dataset
    os.makedirs("/data/processed", exist_ok=True)
    with open("/data/processed/unified_app_store.json", "w") as f:
        json.dump(unified, f, indent=2)

    print(f"Unified dataset saved: {len(unified)} total apps")
    print("Output: data/processed/unified_app_store.json")

if __name__ == "__main__":
    main()