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
# Get a free API key at https://console.groq.com/keys
# Set it as an environment variable, don't hardcode it here:
#   export GROQ_API_KEY="your-key-here"        (Mac/Linux)
#   setx GROQ_API_KEY "your-key-here"           (Windows)
GROQ_MODEL = "openai/gpt-oss-20b"   # more reliable tool calling than llama-3.1-8b-instant
OPENWEATHER_API_KEY_NOTE = "Get a free key at https://openweathermap.org/api"

# --- Database ---
DB_PATH = os.path.join(BASE_DIR, "database", "onboarding.db")

# --- Chat & Validation ---
MAX_MESSAGE_LENGTH = 2000
MAX_SESSION_TITLE_LENGTH = 80
MAX_HISTORY_MESSAGES = 8

# --- Rate Limiting (requests per window_seconds, per client IP) ---
RATE_LIMIT_ENABLED = True
RATE_LIMITS = {
    "chat": (15, 60),
    "sessions_write": (10, 60),
    "tasks": (20, 60),
    "default": (60, 60),
}