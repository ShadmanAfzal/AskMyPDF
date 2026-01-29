from .config import CHROMA_PATH, COLLECTION_NAME
import chromadb
import ollama

class ChromaClient:
    def __init__(self):
        self.client = chromadb.PersistentClient(path=CHROMA_PATH)
        self.collection = self.client.get_or_create_collection(name=COLLECTION_NAME)

    def generate_embeddings(self, text):
        result = ollama.embeddings(prompt=text, model="nomic-embed-text")
        return result["embedding"]

    def search(self, query, k) -> chromadb.QueryResult:
        query_embedding = self.generate_embeddings(query)
        
        results = self.collection.query(
            query_embeddings=[query_embedding],
            n_results=k,
            include=["metadatas", "documents", "distances"],
        )

        return results
    
    def build_context(self, results: chromadb.QueryResult) -> str:
        documents = results["documents"][0]
        metadatas = results["metadatas"][0]

        context_chunks = []

        for doc, meta in zip(documents, metadatas):
            context_chunks.append(
                f"[Source: {meta['source']} | Chunk: {meta['chunk']}]\n{doc}"
            )

        return "\n\n---\n\n".join(context_chunks)
