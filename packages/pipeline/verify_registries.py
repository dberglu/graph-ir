from neo4j import GraphDatabase

URI = "bolt://localhost:7688"
AUTH = ("admin", "admin")

def verify_registries():
    driver = GraphDatabase.driver(URI, auth=AUTH)
    with driver.session() as session:
        print("--- Verifying External Registries ---")
        
        # 1. Check for Jurisdiction
        print("\nChecking for Jurisdictions:")
        result = session.run("""
            MATCH (c:Company)-[:REGISTERED_IN]->(j:Jurisdiction)
            RETURN c.name, j.name, c.registered_address
            LIMIT 5
        """)
        for r in result:
            print(f"  - {r['c.name']} -> {r['j.name']} ({r['c.registered_address']})")

        # 2. Check for Industry
        print("\nChecking for Industries:")
        result = session.run("""
            MATCH (c:Company)-[:IN_INDUSTRY]->(i:Industry)
            RETURN c.name, i.name
            LIMIT 5
        """)
        for r in result:
            print(f"  - {r['c.name']} -> {r['i.name']}")

        # 3. Check for Headquarters
        print("\nChecking for Headquarters:")
        result = session.run("""
            MATCH (c:Company)-[:HEADQUARTERED_IN]->(l:Location)
            RETURN c.name, l.city, l.country
            LIMIT 5
        """)
        for r in result:
            print(f"  - {r['c.name']} -> {r['l.city']}, {r['l.country']}")

    driver.close()

if __name__ == "__main__":
    verify_registries()
