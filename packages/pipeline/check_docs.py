from neo4j import GraphDatabase

URI = "bolt://localhost:7688"
AUTH = ("admin", "admin")

def check_docs():
    driver = GraphDatabase.driver(URI, auth=AUTH)
    with driver.session() as session:
        print("Checking Document Nodes...")
        
        # Count Documents
        count = session.run("MATCH (d:Document) RETURN count(d) as c").single()['c']
        print(f"Total Documents: {count}")
        
        # Check Types
        result = session.run("MATCH (d:Document) RETURN d.doc_type, count(d) as c")
        types = list(result)
        for t in types:
            print(f" - {t['d.doc_type']}: {t['c']}")
            
        # Check Relationships
        print("\nRelationships:")
        result = session.run("""
            MATCH (d:Document)-[r]->(n)
            RETURN type(r) as rel_type, labels(n)[0] as target_label, count(r) as c
        """)
        rels = list(result)
        for r in rels:
            print(f" - Document -[{r['rel_type']}]-> {r['target_label']}: {r['c']}")

    driver.close()

if __name__ == "__main__":
    check_docs()
