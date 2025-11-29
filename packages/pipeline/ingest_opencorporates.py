import os
import pandas as pd
from graph_writer import GraphWriter

# Configuration
DATA_DIR = "../../data"
COMPANIES_FILE = os.path.join(DATA_DIR, "companies.csv")
URI = "bolt://localhost:7688"
AUTH = ("admin", "admin")

# Mock Data for OpenCorporates
# In a real system, this would be fetched from api.opencorporates.com
MOCK_REGISTRY_DATA = {
    "AAPL": {"jurisdiction_code": "us_ca", "jurisdiction_name": "California", "registered_address": "One Apple Park Way, Cupertino, CA"},
    "MSFT": {"jurisdiction_code": "us_wa", "jurisdiction_name": "Washington", "registered_address": "One Microsoft Way, Redmond, WA"},
    "AMZN": {"jurisdiction_code": "us_de", "jurisdiction_name": "Delaware", "registered_address": "410 Terry Avenue North, Seattle, WA"},
    "GOOGL": {"jurisdiction_code": "us_de", "jurisdiction_name": "Delaware", "registered_address": "1600 Amphitheatre Parkway, Mountain View, CA"},
    "META": {"jurisdiction_code": "us_de", "jurisdiction_name": "Delaware", "registered_address": "1 Hacker Way, Menlo Park, CA"},
    "TSLA": {"jurisdiction_code": "us_de", "jurisdiction_name": "Delaware", "registered_address": "1 Tesla Road, Austin, TX"},
    "NVDA": {"jurisdiction_code": "us_de", "jurisdiction_name": "Delaware", "registered_address": "2788 San Tomas Expressway, Santa Clara, CA"},
    "NFLX": {"jurisdiction_code": "us_de", "jurisdiction_name": "Delaware", "registered_address": "100 Winchester Circle, Los Gatos, CA"},
    "DIS": {"jurisdiction_code": "us_de", "jurisdiction_name": "Delaware", "registered_address": "500 South Buena Vista Street, Burbank, CA"},
    "NKE": {"jurisdiction_code": "us_or", "jurisdiction_name": "Oregon", "registered_address": "One Bowerman Drive, Beaverton, OR"},
}

def ingest_opencorporates():
    print("--- Ingesting OpenCorporates Data (Mock) ---")
    
    if not os.path.exists(COMPANIES_FILE):
        print("Companies file not found.")
        return

    df = pd.read_csv(COMPANIES_FILE)
    writer = GraphWriter(URI, AUTH)
    
    count = 0
    for index, row in df.iterrows():
        ticker = row['ticker']
        company_id = row['company_id']
        
        if ticker in MOCK_REGISTRY_DATA:
            data = MOCK_REGISTRY_DATA[ticker]
            print(f"Processing {ticker} -> {data['jurisdiction_name']}")
            
            writer.write_registry_data(
                company_id=company_id,
                jurisdiction_code=data['jurisdiction_code'],
                jurisdiction_name=data['jurisdiction_name'],
                registered_address=data['registered_address']
            )
            count += 1
            
    writer.close()
    print(f"Ingested registry data for {count} companies.")

if __name__ == "__main__":
    ingest_opencorporates()
