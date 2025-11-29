from neo4j import GraphDatabase
from models import ExtractionResult
import hashlib

class GraphWriter:
    def __init__(self, uri, auth):
        self.driver = GraphDatabase.driver(uri, auth=auth)

    def close(self):
        self.driver.close()

    def write_document(self, doc_id, title, doc_type, date, url, issuer_id, extraction: ExtractionResult):
        with self.driver.session() as session:
            # Create Document Node
            session.run("""
                MERGE (d:Document {doc_id: $doc_id})
                SET d.title = $title,
                    d.doc_type = $doc_type,
                    d.publish_date = $date,
                    d.source_url = $url,
                    d.issuer_company_id = $issuer_id
            """, doc_id=doc_id, title=title, doc_type=doc_type, date=date, url=url, issuer_id=issuer_id)

            # Link Document to Issuer
            session.run("""
                MATCH (d:Document {doc_id: $doc_id})
                MATCH (c:Company {company_id: $issuer_id})
                MERGE (d)-[:ISSUED_BY]->(c)
            """, doc_id=doc_id, issuer_id=issuer_id)

            # Process People
            for person in extraction.people:
                # Global ID for cross-company linking
                pid = hashlib.md5(person.name.lower().strip().encode()).hexdigest()
                
                session.run("""
                    MERGE (p:Person {person_id: $pid})
                    ON CREATE SET p.name = $name
                    WITH p
                    MATCH (d:Document {doc_id: $doc_id})
                    MERGE (d)-[r:MENTIONS_PERSON]->(p)
                    SET r.confidence = $confidence, r.role_context = $role
                """, pid=pid, name=person.name, doc_id=doc_id, confidence=person.confidence, role=person.role)
                
                # Create HOLDS_ROLE edge if role info is present
                if person.role or person.title:
                    session.run("""
                        MATCH (p:Person {person_id: $pid})
                        MATCH (c:Company {company_id: $issuer_id})
                        MERGE (p)-[r:HOLDS_ROLE]->(c)
                        SET r.title = $title,
                            r.role_type = $role_type,
                            r.start_date = $start_date,
                            r.end_date = $end_date,
                            r.source_doc_id = $doc_id
                    """, pid=pid, issuer_id=issuer_id, 
                         title=person.title or person.role, 
                         role_type=person.role_type or "Other",
                         start_date=person.start_date,
                         end_date=person.end_date,
                         doc_id=doc_id)

            # Process Topics
            for topic in extraction.topics:
                tid = hashlib.md5(topic.label.lower().encode()).hexdigest()
                session.run("""
                    MERGE (t:Topic {topic_id: $tid})
                    ON CREATE SET t.label = $label, t.category = $category
                    WITH t
                    MATCH (d:Document {doc_id: $doc_id})
                    MERGE (d)-[r:DISCUSSES_TOPIC]->(t)
                    SET r.importance = $importance
                """, tid=tid, label=topic.label, category=topic.category, doc_id=doc_id, importance=topic.importance)
                
                # Aggregate to Company (Simple Counter/Sum)
                session.run("""
                    MATCH (c:Company {company_id: $issuer_id})
                    MATCH (t:Topic {topic_id: $tid})
                    MERGE (c)-[r:FOCUSED_ON]->(t)
                    ON CREATE SET r.weight = $importance
                    ON MATCH SET r.weight = r.weight + $importance
                """, issuer_id=issuer_id, tid=tid, importance=topic.importance)

            # Process Mentioned Companies (Simple)
            for company in extraction.companies:
                # Clean name for ID generation
                clean_name = "".join(e for e in company.name if e.isalnum()).upper()
                company_id = 'EXT_' + clean_name
                
                session.run("""
                    MATCH (d:Document {doc_id: $doc_id})
                    MERGE (c:Company {company_id: $company_id})
                    ON CREATE SET c.name = $name, c.type = 'external'
                    MERGE (d)-[r:MENTIONS_COMPANY]->(c)
                    SET r.confidence = $confidence
                """, doc_id=doc_id, name=company.name, company_id=company_id, confidence=company.confidence)

            # Process Events (NEW)
            for event in extraction.events:
                eid = hashlib.md5((event.type + event.description + (event.date or "")).encode()).hexdigest()
                session.run("""
                    MATCH (d:Document {doc_id: $doc_id})
                    MATCH (c:Company {company_id: $issuer_id})
                    MERGE (e:Event {event_id: $eid})
                    ON CREATE SET e.type = $type, 
                                  e.headline = $headline,
                                  e.description = $desc, 
                                  e.date = $date
                    MERGE (d)-[:REPORTS_EVENT]->(e)
                    MERGE (c)-[:EXPERIENCED_EVENT]->(e)
                """, doc_id=doc_id, issuer_id=issuer_id, eid=eid, 
                     type=event.type, headline=event.headline, desc=event.description, date=event.date)

    def write_registry_data(self, company_id, jurisdiction_code, jurisdiction_name, registered_address):
        with self.driver.session() as session:
            session.run("""
                MATCH (c:Company {company_id: $cid})
                MERGE (j:Jurisdiction {code: $jcode})
                ON CREATE SET j.name = $jname
                MERGE (c)-[:REGISTERED_IN]->(j)
                SET c.registered_address = $addr
            """, cid=company_id, jcode=jurisdiction_code, jname=jurisdiction_name, addr=registered_address)

    def write_wikidata_enrichment(self, company_id, industry, hq_city, hq_country):
        with self.driver.session() as session:
            session.run("""
                MATCH (c:Company {company_id: $cid})
                
                MERGE (i:Industry {name: $industry})
                MERGE (c)-[:IN_INDUSTRY]->(i)
                
                MERGE (l:Location {name: $city + ", " + $country})
                ON CREATE SET l.city = $city, l.country = $country, l.type = 'City'
                MERGE (c)-[:HEADQUARTERED_IN]->(l)
            """, cid=company_id, industry=industry, city=hq_city, country=hq_country)

    def write_patent_data(self, company_id, patent_id, title, date, tech_class, inventors):
        with self.driver.session() as session:
            session.run("""
                MATCH (c:Company {company_id: $cid})
                
                MERGE (p:Patent {patent_id: $pid})
                ON CREATE SET p.title = $title, p.date = $date
                MERGE (c)-[:ASSIGNED_TO]->(p)
                
                MERGE (tc:TechnologyClass {name: $tech_class})
                MERGE (p)-[:HAS_TECH_CLASS]->(tc)
                
                // Aggregate Tech Class to Company for quick lookup
                MERGE (c)-[r:ACTIVE_IN_TECH]->(tc)
                ON CREATE SET r.count = 1
                ON MATCH SET r.count = r.count + 1
            """, cid=company_id, pid=patent_id, title=title, date=date, tech_class=tech_class)
            
            for inventor_name in inventors:
                # Simple inventor ID
                iid = "INV_" + hashlib.md5(inventor_name.encode()).hexdigest()
                session.run("""
                    MATCH (p:Patent {patent_id: $pid})
                    MERGE (i:Inventor {inventor_id: $iid})
                    ON CREATE SET i.name = $name
                    MERGE (i)-[:INVENTED]->(p)
                """, pid=patent_id, iid=iid, name=inventor_name)
