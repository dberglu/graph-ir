from neo4j import GraphDatabase

URI = "bolt://localhost:7688"
AUTH = ("admin", "admin")

def verify_board():
    driver = GraphDatabase.driver(URI, auth=AUTH)
    with driver.session() as session:
        print("Verifying Board Connections...")
        
        # 1. Check Directors for Nike
        print("\n--- Nike Directors ---")
        result = session.run("""
            MATCH (p:Person)-[r:AFFILIATED_WITH]->(c:Company {company_id: 'PUB_NKE'})
            RETURN p.name, r.role
        """)
        directors = list(result)
        for d in directors:
            print(f" - {d['p.name']} ({d['r.role']})")
            
        # 2. Check for Cross-Company Links (The Boardroom Web)
        print("\n--- Cross-Company Links ---")
        result = session.run("""
            MATCH (c1:Company)<-[:AFFILIATED_WITH]-(p:Person)-[:AFFILIATED_WITH]->(c2:Company)
            WHERE c1.company_id <> c2.company_id
            RETURN p.name, c1.name, c2.name
        """)
        links = list(result)
        for l in links:
            print(f" - {l['p.name']} links {l['c1.name']} <--> {l['c2.name']}")

    driver.close()

if __name__ == "__main__":
    verify_board()
