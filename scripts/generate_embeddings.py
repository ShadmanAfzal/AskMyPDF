from pypdf import PdfReader
import ollama
import chromadb
import os

client = chromadb.PersistentClient(path='./chroma')
collection = client.get_or_create_collection(name="pdf_rag_system")


def get_pdf_files(directory):
    return [
        os.path.join(directory, f)
        for f in os.listdir(directory)
        if f.lower().endswith(".pdf")
    ]


def load_pdf(pdf_path):
    reader = PdfReader(pdf_path)
    file_content = ""

    for page in reader.pages:
        file_content += page.extract_text()

    return file_content


def chunk_text(text, chunk_size=1000, chunk_overlap=200):
    chunk = []
    start = 0
    while start < len(text):
        end = min(start + chunk_size, len(text))
        chunk.append(text[start:end])
        start += chunk_size - chunk_overlap

    return chunk

def generate_embeddings(text):
    result = ollama.embeddings(prompt=text, model="nomic-embed-text")
    return result["embedding"]


def get_indexed_pdfs():
    results = collection.get(include=["metadatas"])

    indexed_files = set()
    for meta in results.get("metadatas", []):
        if meta and "source" in meta:
            indexed_files.add(meta["source"])

    return indexed_files


def index_path(path):
    chunks = chunk_text(load_pdf(path))

    for i, chunk in enumerate(chunks):
        collection.add(
            ids=[f"{path}_{i}"],
            documents=[chunk],
            embeddings=[generate_embeddings(chunk)],
            metadatas=[{"source": path, "chunk": i}],
        )

def index_directory(directory):
    indexed_pdfs = get_indexed_pdfs()
    pdf_files = get_pdf_files(directory)

    new_pdfs = set(pdf_files) - indexed_pdfs

    if not new_pdfs:
        return print("No new PDFs to index...")

    for pdf in new_pdfs:
        print(f"Indexing {pdf}...")
        index_path(pdf)

    print("Indexing complete")
    
if __name__ == "__main__":
    index_directory("./pdf")