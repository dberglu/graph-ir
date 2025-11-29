import os
import pandas as pd
import requests
from bs4 import BeautifulSoup
from urllib.parse import urljoin
import time

# Configuration
DATA_DIR = "../../data"
RAW_DIR = os.path.join(DATA_DIR, "raw", "press_releases")
COMPANIES_FILE = os.path.join(DATA_DIR, "companies.csv")

def scrape_press_releases(limit=None):
    if not os.path.exists(RAW_DIR):
        os.makedirs(RAW_DIR)

    df = pd.read_csv(COMPANIES_FILE)
    if limit:
        df = df.head(limit)
    
    # Headers to mimic a browser
    headers = {
        'User-Agent': 'Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.114 Safari/537.36'
    }

    for index, row in df.iterrows():
        company_name = row['name']
        ir_url = row['ir_url']
        ticker = row['ticker'] if pd.notna(row['ticker']) else row['company_id']
        
        if pd.isna(ir_url) or not ir_url:
            print(f"Skipping {company_name} (No IR URL)")
            continue

        print(f"Scraping {company_name} IR Page: {ir_url}")
        
        try:
            response = requests.get(ir_url, headers=headers, timeout=10)
            if response.status_code != 200:
                print(f"  - Failed to fetch {ir_url}: Status {response.status_code}")
                continue

            soup = BeautifulSoup(response.text, 'html.parser')
            
            # Heuristic: Find links containing "release", "news", or dates
            links = []
            for a in soup.find_all('a', href=True):
                text = a.get_text().lower()
                href = a['href']
                if 'release' in text or 'news' in text or '2024' in text or '2025' in text:
                    full_url = urljoin(ir_url, href)
                    links.append((text.strip(), full_url))

            # Deduplicate and take top 5
            unique_links = list({url: text for text, url in links}.items())[:5]
            
            for i, (url, text) in enumerate(unique_links):
                print(f"    - Found: {text[:50]}... -> {url}")
                
                # Download the content
                try:
                    pr_response = requests.get(url, headers=headers, timeout=10)
                    if pr_response.status_code == 200:
                        filename = f"{ticker}_PR_{i}.html"
                        with open(os.path.join(RAW_DIR, filename), 'w', encoding='utf-8') as f:
                            f.write(pr_response.text)
                except Exception as e:
                    print(f"    - Failed to download PR: {e}")
                
                time.sleep(1) # Be polite

        except Exception as e:
            print(f"  - Error scraping {company_name}: {e}")

if __name__ == "__main__":
    import argparse
    parser = argparse.ArgumentParser()
    parser.add_argument("--limit", type=int, help="Limit number of companies to process")
    parser.add_argument("--csv", type=str, default=COMPANIES_FILE, help="Path to companies CSV")
    args = parser.parse_args()
    
    if args.csv:
        COMPANIES_FILE = args.csv

    scrape_press_releases(limit=args.limit)
