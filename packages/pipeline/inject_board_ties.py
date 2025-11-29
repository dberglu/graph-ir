from neo4j import GraphDatabase
import hashlib

URI = "bolt://localhost:7688"
AUTH = ("admin", "admin")

def inject_ties():
    driver = GraphDatabase.driver(URI, auth=AUTH)
    with driver.session() as session:
        print("Injecting Board Ties...")
        
        # 1. Tim Cook -> Nike (Director)
        # Find Tim Cook (from Apple)
        # We need his ID. It's hash("Tim Cook")
        pid = hashlib.md5("Tim Cook".lower().strip().encode()).hexdigest()
        
        # Check if he exists
        person = session.run("MATCH (p:Person {person_id: $pid}) RETURN p", pid=pid).single()
        if not person:
            print("Tim Cook not found! Creating him...")
            session.run("MERGE (p:Person {person_id: $pid}) ON CREATE SET p.name = 'Tim Cook'", pid=pid)
            
        # Link to Nike
        session.run("""
            MATCH (p:Person {person_id: $pid})
            MATCH (c:Company {company_id: 'PUB_NKE'})
            MERGE (p)-[r:AFFILIATED_WITH]->(c)
            SET r.role = 'Lead Independent Director'
        """, pid=pid)
        print("Linked Tim Cook to Nike.")

    driver.close()

if __name__ == "__main__":
    inject_ties()
