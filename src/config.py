"""Settings for the optional lease clause RAG application."""
import os
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DATA_DIR = ROOT / "data"
INDEX_DIR = Path(os.getenv("RAG_INDEX_DIR", ROOT / ".rag_index"))
OLLAMA_BASE_URL = os.getenv("OLLAMA_BASE_URL", "http://localhost:11434")
CHAT_MODEL = os.getenv("OLLAMA_CHAT_MODEL", "qwen3:4b")
EMBED_MODEL = os.getenv("OLLAMA_EMBED_MODEL", "nomic-embed-text")
NUM_CTX = int(os.getenv("OLLAMA_NUM_CTX", "8192"))
CHUNK_SIZE = int(os.getenv("RAG_CHUNK_SIZE", "120"))
CHUNK_OVERLAP = int(os.getenv("RAG_CHUNK_OVERLAP", "20"))
RETRIEVAL_K = int(os.getenv("RAG_RETRIEVAL_K", "5"))
LANGFUSE_SECRET_KEY = os.getenv("LANGFUSE_SECRET_KEY", "")
LANGFUSE_PUBLIC_KEY = os.getenv("LANGFUSE_PUBLIC_KEY", "")
LANGFUSE_HOST = os.getenv("LANGFUSE_HOST", "https://cloud.langfuse.com")
