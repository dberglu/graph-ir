import os
import pandas as pd
from neo4j import GraphDatabase
import time

# Configuration
URI = "bolt://localhost:7688"
AUTH = ("admin", "admin")
DATA_DIR = "../../data"
COMPANIES_FILE = os.path.join(DATA_DIR, "companies.csv")

def setup_schema(driver):
    print("Setting up schema (Constraints & Indexes)...")
    with driver.session() as session:
        # Constraints
        session.run("CREATE CONSTRAINT ON (c:Company) ASSERT c.company_id IS UNIQUE;")
        session.run("CREATE CONSTRAINT ON (p:Person) ASSERT p.person_id IS UNIQUE;")
        session.run("CREATE CONSTRAINT ON (t:Topic) ASSERT t.topic_id IS UNIQUE;")
        session.run("CREATE CONSTRAINT ON (d:Document) ASSERT d.doc_id IS UNIQUE;")
        
        # New Constraints (Phase 2-3)
        session.run("CREATE CONSTRAINT ON (e:Event) ASSERT e.event_id IS UNIQUE;")
        session.run("CREATE CONSTRAINT ON (pt:Patent) ASSERT pt.patent_id IS UNIQUE;")
        session.run("CREATE CONSTRAINT ON (j:Jurisdiction) ASSERT j.code IS UNIQUE;")
        session.run("CREATE CONSTRAINT ON (inv:Inventor) ASSERT inv.inventor_id IS UNIQUE;")

        # Indexes
        session.run("CREATE INDEX ON :Company(name);")
        session.run("CREATE INDEX ON :Person(name);")
        session.run("CREATE INDEX ON :Topic(label);")
        
        # New Indexes (Phase 2-3)
        session.run("CREATE INDEX ON :TechnologyClass(name);")
        session.run("CREATE INDEX ON :Industry(name);")
        session.run("CREATE INDEX ON :Location(city);")
        session.run("CREATE INDEX ON :Location(country);")
        
        print("Schema setup complete.")

def load_companies(driver):
    print("Loading companies from CSV...")
    if not os.path.exists(COMPANIES_FILE):
        print("Companies file not found.")
        return

    df = pd.read_csv(COMPANIES_FILE)
    
    with driver.session() as session:
        for index, row in df.iterrows():
            query = """
            MERGE (c:Company {company_id: $company_id})
            SET c.name = $name,
                c.ticker = $ticker,
                c.type = $type,
                c.homepage_url = $homepage_url,
                c.ir_url = $ir_url
            """
            session.run(query, 
                        company_id=row['company_id'],
                        name=row['name'],
                        ticker=row['ticker'] if pd.notna(row['ticker']) else None,
                        type=row['type'],
                        homepage_url=row['homepage_url'],
                        ir_url=row['ir_url'] if pd.notna(row['ir_url']) else None
            )
    print(f"Loaded {len(df)} companies.")

def main():
    # Wait for Memgraph to be ready
    max_retries = 10
    for i in range(max_retries):
        try:
            driver = GraphDatabase.driver(URI, auth=AUTH)
            driver.verify_connectivity()
            print("Connected to Memgraph.")
            break
        except Exception as e:
            print(f"Waiting for Memgraph... ({i+1}/{max_retries})")
            time.sleep(2)
    else:
        print("Could not connect to Memgraph.")
        return

    try:
        setup_schema(driver)
        load_companies(driver)
    except Exception as e:
        print(f"Error during setup: {e}")
    finally:
        driver.close()

if __name__ == "__main__":
    main()
