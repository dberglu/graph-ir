from neo4j import GraphDatabase

URI = "bolt://localhost:7688"
AUTH = ("admin", "admin")

def debug_nike():
    driver = GraphDatabase.driver(URI, auth=AUTH)
    with driver.session() as session:
        print("Checking Nike Documents...")
        # 0. Check if Company exists
        company = session.run("MATCH (c:Company {company_id: 'PUB_NKE'}) RETURN c").single()
        if company:
            print("Found Company: PUB_NKE")
        else:
            print("ERROR: Company PUB_NKE not found!")

        # 1. Check if we have documents for Nike
        result = list(session.run("MATCH (c:Company {company_id: 'PUB_NKE'})<-[:ISSUED_BY]-(d:Document) RETURN d.doc_id, d.source"))
        print(f"Found {len(result)} documents for Nike.")
        for r in result:
            print(f" - {r['d.doc_id']} ({r['d.source']})")
            
            # 2. Check people mentioned in these docs
            people = list(session.run("""
                MATCH (d:Document {doc_id: $did})-[r:MENTIONS_PERSON]->(p:Person) 
                RETURN p.name, r.role_context
            """, did=r['d.doc_id']))
            print(f"   - Mentions {len(people)} people:")
            for p in people:
                print(f"     - {p['p.name']} (Role: {p['r.role_context']})")

        # 3. Check for orphaned documents
        orphans = list(session.run("""
            MATCH (d:Document)
            OPTIONAL MATCH (d)-[:ISSUED_BY]->(c:Company)
            WHERE c IS NULL
            RETURN d.doc_id, d.source_url, d.issuer_company_id
            LIMIT 10
        """))
        print(f"Found {len(orphans)} orphaned documents.")
        for o in orphans:
            print(f" - Orphan: {o['d.doc_id']} | {o['d.source_url']} (Issuer ID: {o['d.issuer_company_id']})")
        
        # 4. Check for documents linked to EXT_ companies
        ext_links = list(session.run("MATCH (c:Company)<-[:ISSUED_BY]-(d:Document) WHERE c.company_id STARTS WITH 'EXT_' RETURN c.name, c.company_id, count(d) as doc_count"))
        print(f"Found {len(ext_links)} EXT_ companies with documents.")
        for l in ext_links:
            print(f" - {l['c.name']} ({l['c.company_id']}): {l['doc_count']} docs")

    driver.close()

if __name__ == "__main__":
    debug_nike()
