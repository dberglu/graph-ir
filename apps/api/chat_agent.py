from openai import OpenAI
from pydantic import BaseModel
from typing import List, Optional, Dict, Any
import json
import os
from dotenv import load_dotenv
from pathlib import Path

# Load env from pipeline package where it exists
env_path = Path(__file__).parent.parent.parent / "packages" / "pipeline" / ".env"
load_dotenv(dotenv_path=env_path)

client = OpenAI()

from rag_agent import query_rag

class GraphAction(BaseModel):
    type: str # FILTER, FOCUS, RESET, SEARCH, QUESTION
    group: Optional[str] = None # Person, Company, Topic
    node_id: Optional[str] = None
    query: Optional[str] = None # For SEARCH or QUESTION
    criteria: Optional[Dict[str, Any]] = None
    show: Optional[bool] = None

class ChatResponse(BaseModel):
    message: str
    actions: List[GraphAction] = []
    citations: List[Dict[str, Any]] = []

SYSTEM_PROMPT = """
You are the "Graph Commander", an AI assistant for a Knowledge Graph of Companies, People, and Topics.
Your goal is to help the user explore the graph by translating their natural language requests into "Graph Actions".

**Available Actions:**
1. **FILTER**: Show/Hide specific groups.
   - `{"type": "FILTER", "group": "Person", "show": true/false}`
2. **FOCUS**: Zoom into a specific node.
   - `{"type": "FOCUS", "node_id": "..."}`
3. **SEARCH**: Search for an entity.
   - `{"type": "SEARCH", "query": "Tim Cook"}`
4. **RESET**: Reset the view.
   - `{"type": "RESET"}`
5. **QUESTION**: The user is asking a "Why", "How", or "What" question that requires reading documents (RAG).
   - `{"type": "QUESTION", "query": "What are the risks for Apple?"}`
   - Use this when the user asks about risks, strategy, events, or specific details found in text.

**Response Format:**
Return a JSON object with:
- `message`: A natural language response.
- `actions`: A list of action objects.

**Examples:**
User: "Show me the board of Nike."
Response:
{
  "message": "Here is the board of Nike.",
  "actions": [{"type": "SEARCH", "query": "Nike"}, {"type": "FILTER", "group": "Person", "show": true}]
}

User: "What are the supply chain risks for Apple?"
Response:
{
  "message": "Let me check the documents for supply chain risks...",
  "actions": [{"type": "QUESTION", "query": "What are the supply chain risks for Apple?"}]
}
"""

def process_chat_command(query: str) -> ChatResponse:
    try:
        completion = client.chat.completions.create(
            model="gpt-4o",
            messages=[
                {"role": "system", "content": SYSTEM_PROMPT},
                {"role": "user", "content": query}
            ],
            response_format={"type": "json_object"}
        )
        
        content = completion.choices[0].message.content
        data = json.loads(content)
        
        # Check for QUESTION action
        actions = data.get("actions", [])
        for action in actions:
            if action["type"] == "QUESTION":
                # Route to RAG
                print(f"Routing to RAG: {action['query']}")
                rag_response = query_rag(action['query'])
                return ChatResponse(
                    message=rag_response.answer,
                    actions=[], # Clear actions as we answered
                    citations=rag_response.citations
                )
        
        return ChatResponse(**data)
    except Exception as e:
        print(f"Error in chat agent: {e}")
        return ChatResponse(message="I'm sorry, I encountered an error processing your request.", actions=[])
