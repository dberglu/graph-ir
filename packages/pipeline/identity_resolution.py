from neo4j import GraphDatabase

URI = "bolt://localhost:7688"
AUTH = ("admin", "admin")

def run_identity_resolution():
    driver = GraphDatabase.driver(URI, auth=AUTH)
    with driver.session() as session:
        print("--- Running Identity Resolution (Simple Dedupe) ---")
        
        # Find names with > 1 node
        duplicates = session.run("""
            MATCH (p:Person)
            WITH toLower(p.name) as lower_name, collect(p) as nodes, count(p) as count
            WHERE count > 1
            RETURN lower_name, nodes
        """)
        
        count = 0
        for record in duplicates:
            name = record['lower_name']
            nodes = record['nodes']
            # Extract IDs in Python
            ids = [n['person_id'] for n in nodes]
            primary_id = ids[0]
            secondary_ids = ids[1:]
            
            print(f"  - Merging {len(secondary_ids)} duplicates for '{name}' into {primary_id}")
            
            for sec_id in secondary_ids:
                # Move relationships and delete
                # 1. Move MENTIONS_PERSON (incoming)
                session.run("""
                    MATCH (d:Document)-[r:MENTIONS_PERSON]->(s:Person {person_id: $sec_id})
                    MATCH (p:Person {person_id: $prim_id})
                    MERGE (d)-[new_r:MENTIONS_PERSON]->(p)
                    SET new_r = properties(r)
                    DELETE r
                """, sec_id=sec_id, prim_id=primary_id)
                
                # 2. Move AFFILIATED_WITH / HOLDS_ROLE (outgoing)
                session.run("""
                    MATCH (s:Person {person_id: $sec_id})-[r]->(c:Company)
                    MATCH (p:Person {person_id: $prim_id})
                    CALL {
                        WITH r, p, c
                        WITH r, p, c
                        WHERE type(r) = 'AFFILIATED_WITH'
                        MERGE (p)-[new_r:AFFILIATED_WITH]->(c)
                        SET new_r = properties(r)
                        DELETE r
                        RETURN count(*) as cnt1
                    }
                    CALL {
                        WITH r, p, c
                        WITH r, p, c
                        WHERE type(r) = 'HOLDS_ROLE'
                        MERGE (p)-[new_r:HOLDS_ROLE]->(c)
                        SET new_r = properties(r)
                        DELETE r
                        RETURN count(*) as cnt2
                    }
                    RETURN count(*)
                """, sec_id=sec_id, prim_id=primary_id)
                
                # 3. Delete secondary node
                session.run("""
                    MATCH (s:Person {person_id: $sec_id})
                    DETACH DELETE s
                """, sec_id=sec_id)
            
            count += 1

    driver.close()
    print(f"Identity Resolution Complete. Processed {count} names.")

if __name__ == "__main__":
    run_identity_resolution()
