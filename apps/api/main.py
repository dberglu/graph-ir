from fastapi import FastAPI, HTTPException
from neo4j import GraphDatabase
from pydantic import BaseModel
from typing import List, Optional
import os
from dotenv import load_dotenv

load_dotenv()

from fastapi.middleware.cors import CORSMiddleware

app = FastAPI(title="GraphIR POV API")

# CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Database Connection
URI = "bolt://localhost:7688"
AUTH = ("admin", "admin")
driver = GraphDatabase.driver(URI, auth=AUTH)

class Event(BaseModel):
    type: str
    headline: str
    date: Optional[str] = None
    description: Optional[str] = None

class Patent(BaseModel):
    patent_id: str
    title: str
    date: Optional[str] = None
    tech_class: Optional[str] = None

class InnovationProfile(BaseModel):
    top_tech_classes: List[str] = []
    recent_patents: List[Patent] = []

class RegistryData(BaseModel):
    jurisdiction: Optional[str] = None
    registered_address: Optional[str] = None
    industry: Optional[str] = None
    hq_location: Optional[str] = None

# Placeholder models for CompanyDetails, assuming they will be defined or are implicitly handled
# In a real application, these would need full BaseModel definitions if used in response_model
class Person(BaseModel):
    name: str
    role: Optional[str] = None
    id: Optional[str] = None # Added for consistency if Person objects are returned

class Topic(BaseModel):
    label: str
    category: Optional[str] = None
    weight: Optional[float] = None # Added for consistency if Topic objects are returned

class Document(BaseModel):
    title: str
    type: str
    date: Optional[str] = None
    id: Optional[str] = None
    url: Optional[str] = None

class CompanyDetails(BaseModel):
    id: str
    name: str
    description: Optional[str] = None
    homepage_url: Optional[str] = None
    key_people: List[Person] = []
    top_topics: List[Topic] = []
    recent_documents: List[Document] = []
    recent_events: List[Event] = []
    innovation_profile: Optional[InnovationProfile] = None
    registry_data: Optional[RegistryData] = None

class Company(BaseModel):
    company_id: str
    name: str
    ticker: Optional[str] = None
    type: str

@app.get("/")
def read_root():
    return {"status": "ok", "service": "GraphIR POV API"}

@app.get("/graph/explore")
def get_graph_explore():
    with driver.session() as session:
        # Fetch a subgraph: Companies, their top Topics, and key People
        query = """
        MATCH (c:Company)
        OPTIONAL MATCH (c)-[r1:FOCUSED_ON]->(t:Topic)
        WHERE r1.weight > 2  // Filter low relevance
        OPTIONAL MATCH (p:Person)-[r2:AFFILIATED_WITH]->(c)
        RETURN c, t, p, r1, r2 LIMIT 5000
        """
        result = session.run(query)
        
        nodes = {}
        links = []
        
        for record in result:
            c = record["c"]
            t = record["t"]
            p = record["p"]
            
            # Company Node
            if c and c["company_id"] not in nodes:
                nodes[c["company_id"]] = {
                    "id": c["company_id"],
                    "name": c["name"],
                    "group": "Company",
                    "val": 20
                }
            
            # Topic Node & Link
            if t:
                if t["topic_id"] not in nodes:
                    nodes[t["topic_id"]] = {
                        "id": t["topic_id"],
                        "name": t["label"],
                        "group": "Topic",
                        "val": 10 + (record["r1"]["weight"] if record["r1"] else 0)
                    }
                links.append({
                    "source": c["company_id"],
                    "target": t["topic_id"],
                    "value": record["r1"]["weight"] if record["r1"] else 1
                })
                
            # Person Node & Link
            if p:
                if p["person_id"] not in nodes:
                    nodes[p["person_id"]] = {
                        "id": p["person_id"],
                        "name": p["name"],
                        "group": "Person",
                        "val": 5
                    }
                links.append({
                    "source": p["person_id"],
                    "target": c["company_id"],
                    "value": 5
                })
                
        # Get total document count
        doc_count = session.run("MATCH (d:Document) RETURN count(d) as c").single()["c"]
                
        return {
            "nodes": list(nodes.values()),
            "links": links,
            "total_documents": doc_count
        }

@app.get("/companies", response_model=List[Company])
def get_companies():
    with driver.session() as session:
        result = session.run("MATCH (c:Company) RETURN c.company_id AS id, c.name AS name, c.ticker AS ticker, c.type AS type LIMIT 50")
        return [
            Company(company_id=record["id"], name=record["name"], ticker=record["ticker"], type=record["type"])
            for record in result
        ]

@app.get("/companies/{id}", response_model=CompanyDetails)
def get_company_details(id: str):
    with driver.session() as session:
        # Fetch Company Details + Registry + Innovation + Events
        result = session.run("""
            MATCH (c:Company {company_id: $id})
            
            OPTIONAL MATCH (c)-[:REGISTERED_IN]->(j:Jurisdiction)
            OPTIONAL MATCH (c)-[:IN_INDUSTRY]->(i:Industry)
            OPTIONAL MATCH (c)-[:HEADQUARTERED_IN]->(l:Location)
            
            OPTIONAL MATCH (c)-[r:ACTIVE_IN_TECH]->(tc:TechnologyClass)
            WITH c, j, i, l, collect(tc.name) as tech_classes
            
            OPTIONAL MATCH (c)-[:EXPERIENCED_EVENT]->(e:Event)
            WITH c, j, i, l, tech_classes, e
            ORDER BY e.date DESC LIMIT 5
            WITH c, j, i, l, tech_classes, collect(e) as event_nodes
            
            OPTIONAL MATCH (c)-[:ASSIGNED_TO]->(p:Patent)-[:HAS_TECH_CLASS]->(ptc:TechnologyClass)
            WITH c, j, i, l, tech_classes, event_nodes, p, ptc
            ORDER BY p.date DESC LIMIT 5
            WITH c, j, i, l, tech_classes, event_nodes, collect(p) as patent_nodes, collect(ptc.name) as patent_classes
            
            RETURN c.name as name, c.description as description, c.homepage_url as homepage_url, c.registered_address as reg_addr,
                   j.name as jurisdiction, i.name as industry, l.city as hq_city, l.country as hq_country,
                   tech_classes, event_nodes, patent_nodes, patent_classes
        """, id=id).single()

        if not result:
            raise HTTPException(status_code=404, detail="Company not found")

        # Fetch Key People (Detailed)
        people_result = session.run("""
            MATCH (p:Person)-[r:AFFILIATED_WITH|HOLDS_ROLE]->(c:Company {company_id: $id})
            RETURN p.name, p.person_id, r.role as role, r.title as title
            LIMIT 10
        """, id=id)
        key_people = [{"name": record["p.name"], "role": record["title"] or record["role"], "id": record["p.person_id"]} for record in people_result]

        # Fetch Top Topics
        topics_result = session.run("""
            MATCH (c:Company {company_id: $id})-[r:FOCUSED_ON]->(t:Topic)
            RETURN t.label, t.category, r.weight
            ORDER BY r.weight DESC
            LIMIT 10
        """, id=id)
        top_topics = [{"label": record["t.label"], "category": record["t.category"], "weight": record["r.weight"]} for record in topics_result]

        # Fetch Recent Documents
        docs_result = session.run("""
            MATCH (d:Document)-[:ISSUED_BY]->(c:Company {company_id: $id})
            RETURN d.title, d.doc_type, d.publish_date, d.doc_id, d.source_url
            ORDER BY d.publish_date DESC
        """, id=id)
        recent_documents = [
            Document(
                title=record["d.title"],
                type=record["d.doc_type"],
                date=record["d.publish_date"],
                id=record["d.doc_id"],
                url=record["d.source_url"]
            ) for record in docs_result
        ]

        # Construct InnovationProfile
        innovation_profile = None
        if result["tech_classes"] or result["patent_nodes"]:
            patents = []
            if result["patent_nodes"]:
                for i, p_node in enumerate(result["patent_nodes"]):
                    tech_class = result["patent_classes"][i] if i < len(result["patent_classes"]) else None
                    patents.append(Patent(
                        patent_id=p_node["patent_id"],
                        title=p_node["title"],
                        date=p_node["date"],
                        tech_class=tech_class
                    ))
            
            innovation_profile = InnovationProfile(
                top_tech_classes=result["tech_classes"] or [],
                recent_patents=patents
            )

        # Construct Events
        recent_events = []
        if result["event_nodes"]:
            for e_node in result["event_nodes"]:
                recent_events.append(Event(
                    type=e_node.get("type", "Unknown Event"),
                    headline=e_node.get("headline") or "No Headline",
                    date=e_node.get("date"),
                    description=e_node.get("description")
                ))

        # Construct RegistryData
        registry_data = None
        if result["jurisdiction"] or result["reg_addr"] or result["industry"] or result["hq_city"] or result["hq_country"]:
            hq_location = None
            if result["hq_city"] and result["hq_country"]:
                hq_location = f"{result['hq_city']}, {result['hq_country']}"
            elif result["hq_city"]:
                hq_location = result["hq_city"]
            elif result["hq_country"]:
                hq_location = result["hq_country"]

            registry_data = RegistryData(
                jurisdiction=result["jurisdiction"],
                registered_address=result["reg_addr"],
                industry=result["industry"],
                hq_location=hq_location
            )
        
        return {
            "id": id,
            "name": result["name"],
            "description": result["description"],
            "homepage_url": result["homepage_url"],
            "key_people": key_people,
            "top_topics": top_topics,
            "recent_documents": recent_documents,
            "recent_events": recent_events,
            "innovation_profile": innovation_profile,
            "registry_data": registry_data
        }

@app.get("/people/{person_id}")
def get_person_details(person_id: str):
    with driver.session() as session:
        # Basic Info
        info = session.run("MATCH (p:Person {person_id: $id}) RETURN p", id=person_id).single()
        if not info:
            raise HTTPException(status_code=404, detail="Person not found")
        
        person = info["p"]
        
        # Affiliated Companies
        companies = session.run("""
            MATCH (p:Person {person_id: $id})-[r:AFFILIATED_WITH]->(c:Company)
            RETURN c.name AS name, c.company_id AS id, r.role AS role
            LIMIT 20
        """, id=person_id)
        
        company_data = [
            {"name": r["name"], "id": r["id"], "role": r["role"]}
            for r in companies
        ]
        
        return {
            "info": {
                "id": person["person_id"],
                "name": person["name"]
            },
            "affiliations": company_data
        }

@app.get("/topics/{topic_id}")
def get_topic_details(topic_id: str):
    with driver.session() as session:
        # Basic Info
        info = session.run("MATCH (t:Topic {topic_id: $id}) RETURN t", id=topic_id).single()
        if not info:
            raise HTTPException(status_code=404, detail="Topic not found")
        
        topic = info["t"]
        
        # Companies focused on this topic
        companies = session.run("""
            MATCH (c:Company)-[r:FOCUSED_ON]->(t:Topic {topic_id: $id})
            RETURN c.name AS name, c.company_id AS id, r.weight AS weight
            ORDER BY r.weight DESC
            LIMIT 20
        """, id=topic_id)
        
        company_data = [
            {"name": r["name"], "id": r["id"], "weight": r["weight"]}
            for r in companies
        ]
        
        return {
            "info": {
                "id": topic["topic_id"],
                "label": topic["label"],
                "category": topic.get("category")
            },
            "companies": company_data
        }

@app.get("/analytics/top-topics")
def get_top_topics():
    with driver.session() as session:
        # Rank topics by number of connected companies
        query = """
        MATCH (c:Company)-[r:FOCUSED_ON]->(t:Topic)
        RETURN t.label AS label, t.topic_id AS id, count(c) AS count
        ORDER BY count DESC
        LIMIT 20
        """
        result = session.run(query)
        return [
            {"id": record["id"], "label": record["label"], "count": record["count"]}
            for record in result
        ]

@app.get("/analytics/top-companies")
def get_top_companies():
    with driver.session() as session:
        # Rank companies by total connections (People + Topics)
        query = """
        MATCH (c:Company)
        OPTIONAL MATCH (c)-[:FOCUSED_ON]->(t:Topic)
        OPTIONAL MATCH (p:Person)-[:AFFILIATED_WITH]->(c)
        WITH c, count(distinct t) as topic_count, count(distinct p) as person_count
        RETURN c.company_id AS id, c.name AS name, (topic_count + person_count) AS total_connections
        ORDER BY total_connections DESC
        LIMIT 20
        """
        result = session.run(query)
        return [
            {"id": record["id"], "name": record["name"], "count": record["total_connections"]}
            for record in result
        ]

from chat_agent import process_chat_command, ChatResponse
from rag_agent import query_rag, RAGResponse

class ChatRequest(BaseModel):
    query: str

class RAGRequest(BaseModel):
    query: str
    company_filter: Optional[str] = None

@app.post("/chat/command", response_model=ChatResponse)
def chat_command(request: ChatRequest):
    return process_chat_command(request.query)

@app.post("/chat/rag", response_model=RAGResponse)
def chat_rag(request: RAGRequest):
    return query_rag(request.query, request.company_filter)

@app.on_event("shutdown")
def shutdown_event():
    driver.close()
