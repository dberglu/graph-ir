import requests
import json

API_URL = "http://localhost:8000"

def verify_api():
    print("--- Verifying API Endpoints ---")
    
    # Test Company Details for Disney
    # Using ID found in DB: PUB_DIS
    company_id = "PUB_DIS"
    print(f"\nFetching details for {company_id}...")
    
    try:
        response = requests.get(f"{API_URL}/companies/{company_id}")
        if response.status_code == 200:
            data = response.json()
            print(f"Name: {data['name']}")
            
            registry = data.get('registry_data') or {}
            print(f"Jurisdiction: {registry.get('jurisdiction')}")
            print(f"Industry: {registry.get('industry')}")
            
            events = data.get('recent_events', [])
            print(f"Events Found: {len(events)}")
            for e in events[:2]:
                print(f"  - [{e['date']}] {e['type']}: {e['headline']}")
                
            patents = data.get('innovation_profile', {}).get('recent_patents', [])
            print(f"Patents Found: {len(patents)}")
            for p in patents[:2]:
                print(f"  - [{p['date']}] {p['title']} ({p['tech_class']})")
                
            print("API Verification Passed.")
        else:
            print(f"API Error: {response.status_code} - {response.text}")
            
    except Exception as e:
        print(f"Connection Error: {e}")

if __name__ == "__main__":
    verify_api()
