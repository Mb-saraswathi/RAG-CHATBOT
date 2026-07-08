import os
from pathlib import Path

# Paths
BASE_DIR = Path(__file__).resolve().parent.parent
UPLOADS_DIR = BASE_DIR / "uploads"
VECTORSTORE_DIR = BASE_DIR / "vectorstore"
ASSETS_DIR = BASE_DIR / "assets"

# Ensure directories exist
os.makedirs(UPLOADS_DIR, exist_ok=True)
os.makedirs(VECTORSTORE_DIR, exist_ok=True)
os.makedirs(ASSETS_DIR, exist_ok=True)

# LLM Configuration
GEMINI_MODEL = "gemini-2.5-flash"
EMBEDDING_MODEL = "models/gemini-embedding-001"

# Chunking Configuration
CHUNK_SIZE = 1000
CHUNK_OVERLAP = 200

# Retriever Configuration
TOP_K = 5

# System Prompt Template
SYSTEM_PROMPT = """You are a document assistant.
Use ONLY the provided context.
If the answer cannot be found in the context, reply exactly:
"I couldn't find that information in the uploaded documents."
Do not make assumptions.

Context:
{context}

Question:
{question}

Answer:
"""
