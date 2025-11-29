from openai import OpenAI
from pydantic import BaseModel
from typing import List, Optional, Dict, Any
import json
import os
from dotenv import load_dotenv
from pathlib import Path
import sys

# Add pipeline to path to import vector_store
sys.path.append(str(Path(__file__).parent.parent.parent / "packages" / "pipeline"))
from vector_store import VectorStore

# Load env from pipeline package
env_path = Path(__file__).parent.parent.parent / "packages" / "pipeline" / ".env"
load_dotenv(dotenv_path=env_path)

client = OpenAI()
vs = VectorStore()

class RAGResponse(BaseModel):
    answer: str
    citations: List[Dict[str, Any]]

SYSTEM_PROMPT = """
You are a Strategic Analyst Assistant. Answer the user's question based ONLY on the provided context.
If the context doesn't contain the answer, say "I don't have enough information in the documents to answer that."

**Citations**:
When you use a piece of information, cite the source document title.
"""

class ReasoningAgent:
    def __init__(self):
        self.client = OpenAI()
        self.vs = VectorStore()
        
    def decompose_query(self, query: str) -> List[str]:
        """Breaks down a complex query into sub-queries."""
        system_prompt = """
        You are an expert research planner. Break down the user's complex question into simple, independent sub-questions that can be answered by searching a database of corporate documents.
        
        Example:
        User: "Compare the AI strategy of Apple and Microsoft."
        Plan: ["What is Apple's AI strategy?", "What is Microsoft's AI strategy?"]
        
        Return ONLY a JSON array of strings.
        """
        
        try:
            completion = self.client.chat.completions.create(
                model="gpt-4o",
                messages=[
                    {"role": "system", "content": system_prompt},
                    {"role": "user", "content": query}
                ],
                response_format={"type": "json_object"}
            )
            content = completion.choices[0].message.content
            plan = json.loads(content)
            return plan.get("questions", [query]) # Expecting {"questions": [...]}
        except Exception as e:
            print(f"Decomposition error: {e}")
            return [query]

    def search(self, query: str, company_filter: Optional[str] = None) -> Dict[str, Any]:
        """Performs a vector search for a single query."""
        where = {}
        if company_filter:
            where["ticker"] = company_filter
            
        results = self.vs.query(query, n_results=3, where=where if where else None)
        
        documents = results['documents'][0]
        metadatas = results['metadatas'][0]
        
        context = ""
        citations = []
        
        for i, doc in enumerate(documents):
            meta = metadatas[i]
            source = meta.get('source', 'Unknown')
            context += f"-- Source: {source} --\n{doc}\n\n"
            citations.append({
                "source": source,
                "text": doc[:100] + "..."
            })
            
        return {"context": context, "citations": citations}

    def run(self, query: str, company_filter: Optional[str] = None) -> RAGResponse:
        print(f"Agent received: {query}")
        
        # 1. Decompose (only if no specific filter, assuming filter implies simple query)
        # Actually, even with filter, "Compare X and Y" might need decomposition if X and Y are topics.
        # For now, let's try to decompose everything.
        
        sub_questions = self.decompose_query(query)
        print(f"Plan: {sub_questions}")
        
        all_context = ""
        all_citations = []
        
        # 2. Execute Sub-Queries
        for sub_q in sub_questions:
            print(f"Executing: {sub_q}")
            # If the sub-question mentions a specific company, we could try to extract it to filter.
            # For now, we rely on the vector store's semantic search.
            result = self.search(sub_q, company_filter)
            all_context += f"### Results for '{sub_q}':\n{result['context']}\n"
            all_citations.extend(result['citations'])
            
        # Deduplicate citations
        unique_citations = {c['source']: c for c in all_citations}.values()
        
        # 3. Synthesize
        system_prompt = """
        You are a Strategic Analyst Assistant. Answer the user's original question based ONLY on the provided context.
        Synthesize the information from the sub-query results into a coherent answer.
        If the context doesn't contain the answer, say "I don't have enough information in the documents to answer that."
        
        **Citations**:
        When you use a piece of information, cite the source document title.
        """
        
        prompt = f"""
        Context:
        {all_context}
        
        Original Question: {query}
        """
        
        try:
            completion = self.client.chat.completions.create(
                model="gpt-4o",
                messages=[
                    {"role": "system", "content": system_prompt},
                    {"role": "user", "content": prompt}
                ]
            )
            
            answer = completion.choices[0].message.content
            return RAGResponse(answer=answer, citations=list(unique_citations))
            
        except Exception as e:
            print(f"Synthesis error: {e}")
            return RAGResponse(answer="Error generating answer.", citations=[])

# Singleton instance
agent = ReasoningAgent()

def query_rag(question: str, company_filter: Optional[str] = None) -> RAGResponse:
    return agent.run(question, company_filter)
