from neo4j import GraphDatabase

URI = "bolt://localhost:7688"
AUTH = ("admin", "admin")

def debug_urls():
    driver = GraphDatabase.driver(URI, auth=AUTH)
    with driver.session() as session:
        print("--- Debugging Document URLs ---")
        
        # Check a few documents
        result = session.run("MATCH (d:Document) RETURN d.title, d.url LIMIT 10")
        for record in result:
            print(f"Title: {record['d.title']}")
            print(f"URL: {record['d.url']}")
            print("-" * 20)
            
        # Count docs with URLs
        count = session.run("MATCH (d:Document) WHERE d.url IS NOT NULL RETURN count(d) as c").single()['c']
        print(f"Total Docs with URL: {count}")
        
        # Count docs without URLs
        missing = session.run("MATCH (d:Document) WHERE d.url IS NULL RETURN count(d) as c").single()['c']
        print(f"Total Docs WITHOUT URL: {missing}")

    driver.close()

if __name__ == "__main__":
    debug_urls()
