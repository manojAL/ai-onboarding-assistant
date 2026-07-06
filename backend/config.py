"""Central config — change models/paths here, nothing else."""

import os

BASE_DIR = os.path.dirname(os.path.abspath(__file__))

# --- RAG ---
DOCS_FOLDER = os.path.join(BASE_DIR, "docs")
CHROMA_PATH = os.path.join(BASE_DIR, "chroma_db")
COLLECTION_NAME = "onboarding_docs"
EMBED_MODEL = "BAAI/bge-small-en-v1.5"   # light, good for 8GB RAM
CHUNK_SIZE = 500
CHUNK_OVERLAP = 50
TOP_K = 3

# --- LLM ---
LLM_MODEL = "llama3.2:1b"   # run offline via: ollama pull llama3.2:1b

# --- Database ---
DB_PATH = os.path.join(BASE_DIR, "database", "onboarding.db")