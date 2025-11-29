from neo4j import GraphDatabase
import os

# Database Connection
URI = "bolt://localhost:7688"
AUTH = ("admin", "admin")

def run_post_processing():
    driver = GraphDatabase.driver(URI, auth=AUTH)
    with driver.session() as session:
        print("Running Post-Processing...")
        
        # 0. Fix Orphaned Documents (Link to Issuer)
        query_orphans = """
        MATCH (d:Document)
        OPTIONAL MATCH (d)-[:ISSUED_BY]->(existing_c:Company)
        WITH d, existing_c
        WHERE existing_c IS NULL
        MATCH (c:Company {company_id: d.issuer_company_id})
        MERGE (d)-[:ISSUED_BY]->(c)
        RETURN count(d) as linked_count
        """
        result_orphans = session.run(query_orphans).single()
        print(f"Linked {result_orphans['linked_count']} orphaned documents to issuers.")

        print("Inferring AFFILIATED_WITH relationships...")
        
        # 1. Link People to Companies based on mentions in 10-Ks/PRs with roles
        # If a person is mentioned in a doc ISSUED_BY a company, and has a role, assume affiliation.
        query = """
        MATCH (p:Person)<-[r1:MENTIONS_PERSON]-(d:Document)-[r2:ISSUED_BY]->(c:Company)
        WHERE r1.role_context IS NOT NULL AND r1.role_context <> 'None'
        MERGE (p)-[r3:AFFILIATED_WITH]->(c)
        ON CREATE SET r3.role = r1.role_context
        RETURN count(r3) as created_count
        """
        result = session.run(query).single()
        print(f"Created {result['created_count']} AFFILIATED_WITH relationships.")
        
        # 2. Link Companies to Topics (Aggregated)
        # If a document discusses a topic, link the company to the topic
        query_topics = """
        MATCH (c:Company)<-[:ISSUED_BY]-(d:Document)-[r:DISCUSSES_TOPIC]->(t:Topic)
        MERGE (c)-[r2:FOCUSED_ON]->(t)
        ON CREATE SET r2.weight = r.weight
        ON MATCH SET r2.weight = r2.weight + r.weight
        RETURN count(r2) as topic_links
        """
        result_topics = session.run(query_topics).single()
        print(f"Aggregated {result_topics['topic_links']} Company-Topic links.")

    driver.close()

if __name__ == "__main__":
    run_post_processing()
