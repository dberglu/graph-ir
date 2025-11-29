from neo4j import GraphDatabase

URI = "bolt://localhost:7688"
AUTH = ("admin", "admin")

def verify_depth():
    driver = GraphDatabase.driver(URI, auth=AUTH)
    with driver.session() as session:
        print("--- Verifying Depth Expansion ---")
        
        # 1. Check for Events
        events = session.run("MATCH (e:Event) RETURN count(e) as c").single()['c']
        print(f"Total Events: {events}")
        if events > 0:
            result = session.run("MATCH (e:Event) RETURN e.type, e.description LIMIT 3")
            sample = list(result)
            for s in sample:
                print(f"  - Event: {s['e.type']} | {s['e.description'][:50]}...")
        
        # 2. Check for 8-Ks
        doc_8k = session.run("MATCH (d:Document {doc_type: '8-K'}) RETURN count(d) as c").single()['c']
        print(f"Total 8-K Filings: {doc_8k}")
        
        # 3. Check Historical Range (10-Ks)
        result = session.run("""
            MATCH (d:Document {doc_type: '10-K'}) 
            RETURN substring(d.publish_date, 0, 4) as year, count(d) as c 
            ORDER BY year
        """)
        years = list(result)
        print("10-K Filings by Year:")
        for y in years:
            print(f"  - {y['year']}: {y['c']}")

    driver.close()

if __name__ == "__main__":
    verify_depth()
