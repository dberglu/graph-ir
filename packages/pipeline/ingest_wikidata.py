import os
import pandas as pd
from graph_writer import GraphWriter

# Configuration
DATA_DIR = "../../data"
COMPANIES_FILE = os.path.join(DATA_DIR, "companies.csv")
URI = "bolt://localhost:7688"
AUTH = ("admin", "admin")

# Mock Data for Wikidata (Industry & HQ)
MOCK_WIKIDATA = {
    "AAPL": {"industry": "Consumer Electronics", "hq_city": "Cupertino", "hq_country": "USA"},
    "MSFT": {"industry": "Software Infrastructure", "hq_city": "Redmond", "hq_country": "USA"},
    "AMZN": {"industry": "E-commerce", "hq_city": "Seattle", "hq_country": "USA"},
    "GOOGL": {"industry": "Internet Services", "hq_city": "Mountain View", "hq_country": "USA"},
    "META": {"industry": "Internet Services", "hq_city": "Menlo Park", "hq_country": "USA"},
    "TSLA": {"industry": "Automotive", "hq_city": "Austin", "hq_country": "USA"},
    "NVDA": {"industry": "Semiconductors", "hq_city": "Santa Clara", "hq_country": "USA"},
    "NFLX": {"industry": "Entertainment", "hq_city": "Los Gatos", "hq_country": "USA"},
    "DIS": {"industry": "Entertainment", "hq_city": "Burbank", "hq_country": "USA"},
    "NKE": {"industry": "Apparel & Footwear", "hq_city": "Beaverton", "hq_country": "USA"},
}

def ingest_wikidata():
    print("--- Ingesting Wikidata (Mock) ---")
    
    if not os.path.exists(COMPANIES_FILE):
        print("Companies file not found.")
        return

    df = pd.read_csv(COMPANIES_FILE)
    writer = GraphWriter(URI, AUTH)
    
    count = 0
    for index, row in df.iterrows():
        ticker = row['ticker']
        company_id = row['company_id']
        
        if ticker in MOCK_WIKIDATA:
            data = MOCK_WIKIDATA[ticker]
            print(f"Processing {ticker} -> {data['industry']} / {data['hq_city']}")
            
            writer.write_wikidata_enrichment(
                company_id=company_id,
                industry=data['industry'],
                hq_city=data['hq_city'],
                hq_country=data['hq_country']
            )
            count += 1
            
    writer.close()
    print(f"Ingested Wikidata for {count} companies.")

if __name__ == "__main__":
    ingest_wikidata()
