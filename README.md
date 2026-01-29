# PDF RAG System

A Retrieval-Augmented Generation (RAG) system built with FastAPI, ChromaDB, and Ollama for querying PDF documents using natural language.

## Features

- **PDF Document Indexing**: Automatically extract and index PDF documents with embeddings
- **Semantic Search**: Query documents using natural language with vector similarity search
- **Streaming Responses**: Real-time streaming answers powered by Ollama
- **Incremental Indexing**: Only processes new PDF files, skipping already indexed documents
- **FastAPI Backend**: RESTful API with automatic documentation

## Tech Stack

- **FastAPI**: Modern web framework for building APIs
- **ChromaDB**: Vector database for storing and querying embeddings
- **Ollama**: Local LLM for generating embeddings and responses
- **PyPDF**: PDF text extraction
- **Pydantic**: Data validation and settings management

## Requirements

- Python >= 3.12
- Ollama installed locally with `nomic-embed-text` model

## Installation

1. Clone the repository:
```bash
git clone <repository-url>
cd RAG-system
```

2. Install dependencies using uv:
```bash
uv sync
```

3. Install Ollama and pull required models:
```bash
ollama pull nomic-embed-text
ollama pull llama3  # or your preferred chat model
```

## Project Structure

```
RAG-system/
├── server/              # FastAPI application
│   ├── main.py         # API routes and endpoints
│   ├── croma_client.py # ChromaDB client wrapper
│   ├── llm.py          # LLM streaming logic
│   ├── config.py       # Configuration settings
│   ├── dependencies.py # FastAPI dependencies
│   └── schema.py       # Pydantic schemas
├── scripts/
│   └── generate_embeddings.py  # PDF indexing script
├── pdf/                # Place your PDF files here
├── chroma/            # ChromaDB persistent storage
└── pyproject.toml     # Project dependencies
```

## Usage

### 1. Index PDF Documents

Place your PDF files in the `pdf/` directory, then run:

```bash
uv run python scripts/generate_embeddings.py
```

This script will:
- Scan the `pdf/` directory for PDF files
- Extract text from each PDF
- Split text into chunks with overlap
- Generate embeddings using Ollama's `nomic-embed-text` model
- Store embeddings in ChromaDB
- Skip already indexed files on subsequent runs

### 2. Start the API Server

```bash
uv run uvicorn server.main:app --reload
```

The server will start at `http://localhost:8000`

### 3. Query Your Documents

**Health Check:**
```bash
curl http://localhost:8000/health
```

**Ask Questions:**
```bash
curl -X POST http://localhost:8000/ask \
  -H "Content-Type: application/json" \
  -d '{
    "question": "What is the main topic of the documents?",
    "top_k": 5
  }'
```

The API will return a streaming response with the answer based on the most relevant document chunks.

## API Documentation

Once the server is running, visit:
- Swagger UI: `http://localhost:8000/docs`
- ReDoc: `http://localhost:8000/redoc`

### Endpoints

#### `GET /health`
Health check endpoint.

**Response:**
```json
{
  "status": "ok"
}
```

#### `POST /ask`
Query the indexed PDF documents.

**Request Body:**
```json
{
  "question": "Your question here",
  "top_k": 5  // Number of relevant chunks to retrieve (optional, default: 5)
}
```

**Response:**
Returns a streaming text response with the answer based on the retrieved context.

## Configuration

Configuration settings are defined in `server/config.py`:

- `CHROMA_PATH`: Path to ChromaDB storage (default: `./chroma`)
- `COLLECTION_NAME`: ChromaDB collection name (default: `pdf_rag_system`)
- `CHAT_MODEL`: Ollama chat model to use

## How It Works

1. **Indexing Phase**:
   - PDFs are read and text is extracted
   - Text is split into overlapping chunks (1000 chars with 200 char overlap)
   - Each chunk is embedded using Ollama's `nomic-embed-text` model
   - Embeddings are stored in ChromaDB with metadata (source file, chunk number)

2. **Query Phase**:
   - User question is embedded using the same model
   - ChromaDB performs vector similarity search to find relevant chunks
   - Top-K most relevant chunks are retrieved with their metadata
   - Context is built from retrieved chunks
   - Ollama LLM generates a streaming answer based on the context

## Dependencies

```toml
chromadb>=1.4.1
fastapi>=0.128.0
ollama>=0.6.1
pydantic>=2.12.5
pypdf>=6.6.2
uvicorn>=0.40.0
```

## License

MIT License

## Contributing

Contributions are welcome! Please feel free to submit a Pull Request.
