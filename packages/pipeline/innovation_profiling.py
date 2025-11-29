from neo4j import GraphDatabase

URI = "bolt://localhost:7688"
AUTH = ("admin", "admin")

def run_innovation_profiling():
    driver = GraphDatabase.driver(URI, auth=AUTH)
    with driver.session() as session:
        print("--- Running Innovation Profiling ---")
        
        # 1. Aggregate Tech Focus
        # Ensure ACTIVE_IN_TECH edges are up to date
        print("Aggregating Technology Focus...")
        session.run("""
            MATCH (c:Company)-[:ASSIGNED_TO]->(p:Patent)-[:HAS_TECH_CLASS]->(tc:TechnologyClass)
            WITH c, tc, count(p) as patent_count
            MERGE (c)-[r:ACTIVE_IN_TECH]->(tc)
            SET r.count = patent_count, r.last_updated = date()
        """)
        
        # 2. Identify "Emerging Tech" (Patents in last 2 years)
        print("Identifying Emerging Tech...")
        # This is a bit complex for a simple script, but we can tag edges
        session.run("""
            MATCH (c:Company)-[:ASSIGNED_TO]->(p:Patent)-[:HAS_TECH_CLASS]->(tc:TechnologyClass)
            WHERE p.date >= '2023-01-01'
            WITH c, tc, count(p) as recent_count
            MATCH (c)-[r:ACTIVE_IN_TECH]->(tc)
            SET r.recent_count = recent_count
        """)

    driver.close()
    print("Innovation Profiling Complete.")

if __name__ == "__main__":
    run_innovation_profiling()
