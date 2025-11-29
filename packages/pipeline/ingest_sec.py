import os
import pandas as pd
from sec_edgar_downloader import Downloader
from datetime import datetime
import sys

# Configuration
TICKERS = ["AAPL", "MSFT", "NKE", "DIS", "CRM", "AMZN", "GOOGL", "META", "NVDA", "TSLA"]
FILING_TYPES = ["10-K", "8-K", "DEF 14A"]
START_YEAR = 2020  # Fetch filings from 2020 onwards
DATA_DIR = "../../data"
COMPANIES_FILE = os.path.join(DATA_DIR, "companies.csv")
USER_AGENT_EMAIL = os.environ.get("SEC_USER_AGENT_EMAIL", "admin@example.com")
USER_AGENT_NAME = os.environ.get("SEC_USER_AGENT_NAME", "GraphIR-POV")

def download_sec_filings(limit=None):
    print(f"Starting SEC Download with UserAgent: {USER_AGENT_NAME} <{USER_AGENT_EMAIL}>")
    
    print(f"Reading companies from {COMPANIES_FILE}")
    if not os.path.exists(COMPANIES_FILE):
        print(f"Error: Companies file not found at {COMPANIES_FILE}")
        return

    df = pd.read_csv(COMPANIES_FILE)
    print(f"Loaded {len(df)} companies.")
    public_companies = df[df['type'] == 'public']
    print(f"Found {len(public_companies)} public companies.")
    
    if limit:
        public_companies = public_companies.head(limit)
    
    dl = Downloader(USER_AGENT_NAME, USER_AGENT_EMAIL, RAW_DIR)
    
    for index, row in public_companies.iterrows():
        ticker = row['ticker']
        company_name = row['name']
        print(f"Processing {company_name} ({ticker})...")
        
        # Download filings
        # 10-K: Annual Reports (Last 5 years for depth)
        # 10-Q: Quarterly Reports (Last 4 quarters)
        # DEF 14A: Proxy Statements (Board/Exec Comp)
        # 8-K: Current Reports (Major Events - Last 10 for recent pulse)
        
        print(f"  - Downloading filings for {ticker}...")
        try:
            dl.get("10-K", ticker, limit=5, download_details=True)
            dl.get("10-Q", ticker, limit=4, download_details=True)
            dl.get("DEF 14A", ticker, limit=2, download_details=True)
            dl.get("8-K", ticker, limit=10, download_details=True)
        except Exception as e:
            print(f"    - Error downloading for {ticker}: {e}")

    print("SEC Download Complete.")

if __name__ == "__main__":
    import argparse
    parser = argparse.ArgumentParser()
    parser.add_argument("--limit", type=int, help="Limit number of companies to process")
    parser.add_argument("--csv", type=str, default=COMPANIES_FILE, help="Path to companies CSV")
    args = parser.parse_args()
    
    # Override global COMPANIES_FILE if arg provided
    if args.csv:
        COMPANIES_FILE = args.csv

    download_sec_filings(limit=args.limit)
