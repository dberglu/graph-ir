from neo4j import GraphDatabase

URI = "bolt://localhost:7688"
AUTH = ("admin", "admin")

def list_companies():
    driver = GraphDatabase.driver(URI, auth=AUTH)
    with driver.session() as session:
        result = session.run("MATCH (c:Company) WHERE c.company_id CONTAINS 'DIS' RETURN c.company_id, c.name")
        print("Companies matching 'DIS':")
        for record in result:
            print(f"  - {record['c.company_id']}: {record['c.name']}")
    driver.close()

if __name__ == "__main__":
    list_companies()
