import os
from openai import OpenAI
from models import ExtractionResult
from dotenv import load_dotenv
import json

# Load environment variables
load_dotenv()

# Initialize OpenAI client
# Assumes OPENAI_API_KEY is set in environment
client = OpenAI()

SYSTEM_PROMPT = """You are an expert financial analyst building a Knowledge Graph.
Extract the following entities from the text:
1. **People**: Key executives, board members, or external partners mentioned.
   - Name: Full name.
   - Title: Specific job title (e.g., "Independent Director", "EVP of Sales").
   - Role Type: Classify as "Board", "Executive", "Advisor", or "Other".
   - Start/End Date: If mentioned (YYYY-MM-DD).
   - Confidence: 0.0-1.0.

2. **Topics**: Strategic themes, risks, or technologies discussed.
   - Importance: 1-5 (5 = Central theme).
   - Category: "Strategy", "Risk", "Financial", "Technology", "ESG".

3. **Companies**: Other companies mentioned (competitors, partners, subsidiaries).

4. **Events**: Significant corporate events found in 8-Ks or Press Releases.
   - Type: "Product_Launch", "Partnership", "M&A", "Leadership_Change", "GenAI_Pivot", "Earnings", "Legal".
   - Headline: Short, catchy headline (e.g., "Company X appoints new CEO").
   - Description: Brief summary.
   - Date: Event date (YYYY-MM-DD).

**Special Instructions**:
- For **Board Members**: Explicitly look for "Director", "Board Committee", "Audit Committee".
- For **Events**: Distinguish between routine updates and strategic moves.
- Return JSON format only.
"""

def extract_from_chunk(text: str) -> ExtractionResult:
    try:
        completion = client.beta.chat.completions.parse(
            model="gpt-4o-mini",
            messages=[
                {"role": "system", "content": SYSTEM_PROMPT},
                {"role": "user", "content": f"Analyze this text:\n\n{text}"},
            ],
            response_format=ExtractionResult,
        )
        return completion.choices[0].message.parsed
    except Exception as e:
        print(f"Extraction Error: {e}")
        return ExtractionResult()
