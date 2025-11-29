from neo4j import GraphDatabase

URI = "bolt://localhost:7688"
AUTH = ("admin", "admin")

def verify_patents():
    driver = GraphDatabase.driver(URI, auth=AUTH)
    with driver.session() as session:
        print("--- Verifying Patent Data ---")
        
        # 1. Check for Patents and Tech Classes
        print("\nChecking for Patents & Tech Classes:")
        result = session.run("""
            MATCH (c:Company)-[:ASSIGNED_TO]->(p:Patent)-[:HAS_TECH_CLASS]->(tc:TechnologyClass)
            RETURN c.name, p.title, tc.name
            LIMIT 5
        """)
        for r in result:
            print(f"  - {r['c.name']} owns '{r['p.title']}' in [{r['tc.name']}]")

        # 2. Check for Inventors
        print("\nChecking for Inventors:")
        result = session.run("""
            MATCH (i:Inventor)-[:INVENTED]->(p:Patent)
            RETURN i.name, p.title
            LIMIT 5
        """)
        for r in result:
            print(f"  - {r['i.name']} invented '{r['p.title']}'")

        # 3. Check for Aggregated Tech Focus
        print("\nChecking for Company Tech Focus:")
        result = session.run("""
            MATCH (c:Company)-[r:ACTIVE_IN_TECH]->(tc:TechnologyClass)
            RETURN c.name, tc.name, r.count
            ORDER BY r.count DESC
            LIMIT 5
        """)
        for r in result:
            print(f"  - {r['c.name']} is active in {r['tc.name']} ({r['r.count']} patents)")

    driver.close()

if __name__ == "__main__":
    verify_patents()
