import os
from neo4j import GraphDatabase
from vector_store import VectorStore
import tiktoken
import hashlib

# Configuration
URI = "bolt://localhost:7688"
AUTH = ("admin", "admin")
CHUNK_SIZE = 1000 # Tokens
CHUNK_OVERLAP = 100

def chunk_text(text, chunk_size=CHUNK_SIZE, overlap=CHUNK_OVERLAP):
    enc = tiktoken.get_encoding("cl100k_base")
    tokens = enc.encode(text)
    
    chunks = []
    for i in range(0, len(tokens), chunk_size - overlap):
        chunk_tokens = tokens[i:i + chunk_size]
        chunk_text = enc.decode(chunk_tokens)
        chunks.append(chunk_text)
    return chunks

def index_documents():
    print("--- Starting Vector Indexing ---")
    
    # 1. Connect to Graph
    driver = GraphDatabase.driver(URI, auth=AUTH)
    
    # 2. Connect to Vector Store
    vs = VectorStore()
    print(f"Current Vector Count: {vs.count()}")
    
    with driver.session() as session:
        # Fetch all documents with their metadata
        query = """
        MATCH (d:Document)-[:ISSUED_BY]->(c:Company)
        RETURN d.doc_id, d.title, d.doc_type, d.publish_date, d.source_url, c.company_id, c.name, c.ticker
        """
        result = session.run(query)
        
        for record in result:
            doc_id = record["d.doc_id"]
            title = record["d.title"]
            doc_type = record["d.doc_type"]
            date = record["d.publish_date"]
            url = record["d.source_url"] # file://...
            company_id = record["c.company_id"]
            ticker = record["c.ticker"]
            
            # Parse file path from URL
            if not url:
                print(f"Skipping {doc_id}: No URL")
                continue
                
            if url.startswith("file://"):
                file_path = url.replace("file://", "")
                
                # If path is just a filename, we need to find it
                if not os.path.exists(file_path):
                    # Try to find it in the data directory
                    # This is a hack because we stored only filenames in some cases
                    # We will search for a file with this name in ../../data
                    found = False
                    for root, dirs, files in os.walk("../../data"):
                        if file_path in files:
                            file_path = os.path.join(root, file_path)
                            found = True
                            break
                    
                    if not found:
                        print(f"Skipping {doc_id}: File {file_path} not found in data dir")
                        continue
            
            print(f"Indexing {ticker} - {doc_type} ({date})...")
                
            print(f"Indexing {ticker} - {doc_type} ({date})...")
            
            try:
                with open(file_path, "r", encoding="utf-8") as f:
                    content = f.read()
                
                # Chunking
                chunks = chunk_text(content)
                
                documents = []
                metadatas = []
                ids = []
                
                for i, chunk in enumerate(chunks):
                    chunk_id = f"{doc_id}_chunk_{i}"
                    documents.append(chunk)
                    ids.append(chunk_id)
                    metadatas.append({
                        "doc_id": doc_id,
                        "company_id": company_id,
                        "ticker": ticker if ticker else "",
                        "doc_type": doc_type,
                        "year": date[:4] if date else "",
                        "chunk_index": i,
                        "source": title
                    })
                
                # Add to Chroma
                if documents:
                    vs.add_documents(documents, metadatas, ids)
                    
            except Exception as e:
                print(f"Error indexing {file_path}: {e}")

    driver.close()
    print(f"Indexing Complete. Total Vectors: {vs.count()}")

if __name__ == "__main__":
    index_documents()
