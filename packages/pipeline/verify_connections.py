from neo4j import GraphDatabase

URI = "bolt://localhost:7688"
AUTH = ("admin", "admin")

def verify_connections(ticker="NVDA"):
    driver = GraphDatabase.driver(URI, auth=AUTH)
    with driver.session() as session:
        print(f"--- Verifying Connections for {ticker} ---")
        
        # Check Topics
        topics = session.run("""
            MATCH (c:Company {ticker: $ticker})-[r:FOCUSED_ON]->(t:Topic)
            RETURN count(t) as c
        """, ticker=ticker).single()['c']
        print(f"Topics: {topics}")
        
        # Check People
        people = session.run("""
            MATCH (p:Person)-[r:AFFILIATED_WITH]->(c:Company {ticker: $ticker})
            RETURN count(p) as c
        """, ticker=ticker).single()['c']
        print(f"People: {people}")
        
        # Check Documents
        docs = session.run("""
            MATCH (d:Document)-[:ISSUED_BY]->(c:Company {ticker: $ticker})
            RETURN count(d) as c
        """, ticker=ticker).single()['c']
        print(f"Documents: {docs}")

    driver.close()

if __name__ == "__main__":
    verify_connections()
