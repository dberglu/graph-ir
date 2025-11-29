import chromadb
from chromadb.utils import embedding_functions
import os
from dotenv import load_dotenv

load_dotenv()

# Use OpenAI Embedding Function
openai_ef = embedding_functions.OpenAIEmbeddingFunction(
    api_key=os.environ.get("OPENAI_API_KEY"),
    model_name="text-embedding-3-small"
)

class VectorStore:
    def __init__(self, persist_path="../../data/chroma_db"):
        self.client = chromadb.PersistentClient(path=persist_path)
        self.collection = self.client.get_or_create_collection(
            name="graphir_docs",
            embedding_function=openai_ef
        )

    def add_documents(self, documents, metadatas, ids, batch_size=100):
        """
        Add documents to the collection in batches.
        """
        total = len(documents)
        for i in range(0, total, batch_size):
            end = min(i + batch_size, total)
            self.collection.add(
                documents=documents[i:end],
                metadatas=metadatas[i:end],
                ids=ids[i:end]
            )
            print(f"  - Added batch {i}-{end} of {total}")
        print(f"Added {total} chunks to vector store.")

    def query(self, query_text, n_results=5, where=None):
        """
        Query the collection.
        where: dict - Optional filter (e.g. {'company_id': 'PUB_AAPL'})
        """
        results = self.collection.query(
            query_texts=[query_text],
            n_results=n_results,
            where=where
        )
        return results

    def count(self):
        return self.collection.count()
