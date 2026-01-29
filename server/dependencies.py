from functools import lru_cache
from .croma_client import ChromaClient

@lru_cache
def get_chroma_client() -> ChromaClient:
    return ChromaClient()
