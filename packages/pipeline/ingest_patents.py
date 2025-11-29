import os
import pandas as pd
from graph_writer import GraphWriter

# Configuration
DATA_DIR = "../../data"
COMPANIES_FILE = os.path.join(DATA_DIR, "companies.csv")
URI = "bolt://localhost:7688"
AUTH = ("admin", "admin")

# Mock Data for Patents (Innovation Signals)
# Simulating a "Crystal Ball" effect:
# - Apple: AR/VR, Wearables
# - Microsoft: Quantum, AI Agents
# - Amazon: Robotics, Drone Delivery
# - Google: Quantum, Generative Video
# - Meta: Haptic Interfaces, Metaverse
# - Tesla: Solid State Batteries, Humanoid Robotics
# - NVIDIA: Photonic Computing, 6G
# - Netflix: Interactive Storytelling AI
# - Disney: Animatronics, Holographic Displays
# - Nike: Smart Fabrics, 3D Printed Footwear

MOCK_PATENTS = {
    "AAPL": [
        {"id": "US-11223344", "title": "Optical Systems for Head-Mounted Display", "date": "2023-05-15", "cpc": "G02B", "tech_class": "AR/VR Hardware", "inventors": ["John Doe"]},
        {"id": "US-11223345", "title": "Bio-Authentication via Wearable Device", "date": "2023-08-22", "cpc": "A61B", "tech_class": "Wearable Health", "inventors": ["Jane Smith"]}
    ],
    "MSFT": [
        {"id": "US-99887766", "title": "Quantum Error Correction Codes", "date": "2023-11-01", "cpc": "G06N", "tech_class": "Quantum Computing", "inventors": ["Alice Johnson"]},
        {"id": "US-99887767", "title": "Autonomous Agent Orchestration", "date": "2024-01-10", "cpc": "G06F", "tech_class": "AI Agents", "inventors": ["Bob Williams"]}
    ],
    "AMZN": [
        {"id": "US-55443322", "title": "Unmanned Aerial Vehicle Delivery System", "date": "2023-06-12", "cpc": "B64C", "tech_class": "Drone Delivery", "inventors": ["Charlie Brown"]},
        {"id": "US-55443323", "title": "Robotic Warehouse Manipulation", "date": "2023-09-05", "cpc": "B25J", "tech_class": "Robotics", "inventors": ["David Miller"]}
    ],
    "GOOGL": [
        {"id": "US-77665544", "title": "Generative Video Synthesis", "date": "2024-02-15", "cpc": "G06T", "tech_class": "Generative AI", "inventors": ["Eve Davis"]},
        {"id": "US-77665545", "title": "Superconducting Qubit Architecture", "date": "2023-12-20", "cpc": "H01L", "tech_class": "Quantum Computing", "inventors": ["Frank Wilson"]}
    ],
    "META": [
        {"id": "US-33221100", "title": "Haptic Feedback Glove", "date": "2023-07-30", "cpc": "G06F", "tech_class": "Haptics", "inventors": ["Grace Lee"]},
        {"id": "US-33221101", "title": "Virtual Reality Social Presence", "date": "2023-10-11", "cpc": "G06Q", "tech_class": "Metaverse", "inventors": ["Henry Clark"]}
    ],
    "TSLA": [
        {"id": "US-88990011", "title": "Solid State Battery Electrolyte", "date": "2024-01-05", "cpc": "H01M", "tech_class": "Solid State Batteries", "inventors": ["Ivy Hall"]},
        {"id": "US-88990012", "title": "Humanoid Robot Actuation", "date": "2023-11-28", "cpc": "B25J", "tech_class": "Robotics", "inventors": ["Jack White"]}
    ],
    "NVDA": [
        {"id": "US-44556677", "title": "Photonic Interconnects for AI Clusters", "date": "2024-03-01", "cpc": "G02B", "tech_class": "Photonic Computing", "inventors": ["Kelly Green"]},
        {"id": "US-44556678", "title": "6G Wireless Signal Processing", "date": "2023-12-15", "cpc": "H04W", "tech_class": "6G Communications", "inventors": ["Liam Scott"]}
    ],
    "NFLX": [
        {"id": "US-22334455", "title": "Interactive Narrative Branching Logic", "date": "2023-09-20", "cpc": "G06F", "tech_class": "Interactive Media", "inventors": ["Mia Young"]}
    ],
    "DIS": [
        {"id": "US-11002299", "title": "Holographic Projection for Theme Parks", "date": "2023-08-10", "cpc": "G03H", "tech_class": "Holography", "inventors": ["Noah King"]},
        {"id": "US-11002300", "title": "Soft Robotics for Animatronics", "date": "2023-11-05", "cpc": "B25J", "tech_class": "Animatronics", "inventors": ["Olivia Hill"]}
    ],
    "NKE": [
        {"id": "US-66778899", "title": "Adaptive Smart Fabric", "date": "2023-10-25", "cpc": "D03D", "tech_class": "Smart Fabrics", "inventors": ["Paul Adams"]},
        {"id": "US-66778900", "title": "3D Printed Midsole Lattice", "date": "2024-01-15", "cpc": "B33Y", "tech_class": "3D Printing", "inventors": ["Quinn Baker"]}
    ]
}

def ingest_patents():
    print("--- Ingesting Patent Data (Mock) ---")
    
    if not os.path.exists(COMPANIES_FILE):
        print("Companies file not found.")
        return

    df = pd.read_csv(COMPANIES_FILE)
    writer = GraphWriter(URI, AUTH)
    
    count = 0
    patent_count = 0
    
    for index, row in df.iterrows():
        ticker = row['ticker']
        company_id = row['company_id']
        
        if ticker in MOCK_PATENTS:
            patents = MOCK_PATENTS[ticker]
            print(f"Processing {ticker} -> {len(patents)} patents")
            
            for p in patents:
                writer.write_patent_data(
                    company_id=company_id,
                    patent_id=p['id'],
                    title=p['title'],
                    date=p['date'],
                    tech_class=p['tech_class'],
                    inventors=p['inventors']
                )
                patent_count += 1
            count += 1
            
    writer.close()
    print(f"Ingested {patent_count} patents for {count} companies.")

if __name__ == "__main__":
    ingest_patents()
