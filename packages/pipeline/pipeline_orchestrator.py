import os
import glob
from bs4 import BeautifulSoup
from agent_extractor import extract_from_chunk
from graph_writer import GraphWriter
from models import ExtractionResult
import hashlib
import json

# Configuration
DATA_DIR = "../../data"
RAW_DIR = os.path.join(DATA_DIR, "raw")
URI = "bolt://localhost:7688"
AUTH = ("admin", "admin")

def parse_html(file_path):
    with open(file_path, 'r', encoding='utf-8') as f:
        content = f.read()
    
    # SEC Filing specific logic: Find the main document
    # Look for <TYPE>10-K or <TYPE>10-Q
    if "sec-edgar-filings" in file_path:
        import re
        # Find the start of the 10-K/10-Q document
        match = re.search(r'<TYPE>(10-K|10-Q).*?<TEXT>(.*?)</TEXT>', content, re.DOTALL | re.IGNORECASE)
        if match:
            content = match.group(2)
            print("  - Found 10-K/10-Q content block.")
        else:
            print("  - Warning: Could not isolate 10-K/10-Q content block. Using full file.")

    soup = BeautifulSoup(content, 'lxml')
    # Remove script and style elements
    for script in soup(["script", "style"]):
        script.decompose()
    text = soup.get_text(separator='\n')
    # Clean up whitespace
    lines = (line.strip() for line in text.splitlines())
    chunks = (phrase.strip() for line in lines for phrase in line.split("  "))
    text = '\n'.join(chunk for chunk in chunks if chunk)
    print(f"--- Text Preview (First 500 chars) ---\n{text[:500]}\n--------------------------------")
    return text[:50000] # Increased limit for better extraction chance

def process_pipeline():
    writer = GraphWriter(URI, AUTH)
    
    # Process Press Releases
    pr_files = glob.glob(os.path.join(RAW_DIR, "press_releases", "*.html"))
    print(f"Found {len(pr_files)} Press Releases.")
    
    for file_path in pr_files:
        filename = os.path.basename(file_path)
        print(f"Processing {filename}...")
        
        # Metadata inference
        parts = filename.split('_')
        ticker = parts[0]
        # In a real system, we'd look up the company_id from ticker
        # Here we assume we can find it or construct it
        issuer_id = f"PUB_{ticker}" # Heuristic based on seed data format
        
        text = parse_html(file_path)
        
        # Extract
        result = extract_from_chunk(text)
        
        # Write
        doc_id = hashlib.md5(filename.encode()).hexdigest()
        writer.write_document(
            doc_id=doc_id,
            title=f"Press Release: {filename}",
            doc_type="PressRelease",
            date="2024-01-01", # Placeholder date
            url=f"file://{filename}",
            issuer_id=issuer_id,
            extraction=result
        )

    # Process SEC Filings (Text/HTML)
    # The SEC downloader creates a complex directory structure.
    # For POV, we'll walk the directory.
    sec_root = os.path.join(RAW_DIR, "sec-edgar-filings")
    if os.path.exists(sec_root):
        for root, dirs, files in os.walk(sec_root):
            for file in files:
                if file.endswith(".txt") or file.endswith(".html"): # Primary document usually
                    file_path = os.path.join(root, file)
                    
                    # Skip if not in focused list (optional, but good for safety)
                    # For now, process everything we downloaded
                        
                    print(f"Processing SEC Filing: {file}...")
                    print(f"  - Path: {file_path}")
                    
                    # Infer metadata from path: .../AAPL/10-K/000.../primary-document.html
                    path_parts = file_path.split(os.sep)
                    try:
                        ticker_idx = path_parts.index("sec-edgar-filings") + 1
                        ticker = path_parts[ticker_idx]
                        doc_type = path_parts[ticker_idx + 1]
                        issuer_id = f"PUB_{ticker}"
                    except:
                        print("  - Could not infer metadata from path. Skipping.")
                        continue
                        
                    text = parse_html(file_path)
                    
                    # Proxy Statement Specific Logic (DEF 14A)
                    if "DEF 14A" in doc_type:
                        print(f"  - Detected Proxy Statement for {ticker}. Focusing on Board Elections...")
                        # Heuristic: Find "Election of Directors" or "Director Nominees"
                        # This is a simple substring search for POV. Real system needs smarter segmentation.
                        import re
                        # Try to find the section and take the next 20k chars (enough for bios)
                        match = re.search(r'(election of directors|director nominees|board of directors)', text, re.IGNORECASE)
                        if match:
                            start_idx = match.start()
                            text = text[start_idx : start_idx + 30000] # Take 30k chars from start of section
                            print("    - Extracted 'Election of Directors' section.")
                        else:
                            print("    - Could not find 'Election of Directors' section. Using start of file.")
                            text = text[:30000]

                    result = extract_from_chunk(text)
                    
                    doc_id = hashlib.md5(file_path.encode()).hexdigest()
                    writer.write_document(
                        doc_id=doc_id,
                        title=f"{doc_type} Filing for {ticker}",
                        doc_type=doc_type,
                        date="2024-01-01", # Placeholder
                        url=f"file://{file}",
                        issuer_id=issuer_id,
                        extraction=result
                    )

    writer.close()
    print("Pipeline Complete.")

if __name__ == "__main__":
    process_pipeline()
