
from pathlib import Path

# Project root directory
BASE_DIR = Path(__file__).resolve().parent.parent

# PDF source directory
DATA_DIR = BASE_DIR / "data"

# Vector database directory
VECTORSTORE_DIR = BASE_DIR / "vectorstore"

# PDF document paths
DEBT_PDF = DATA_DIR / "bcfp_your-money-goals_debt_booklet_print.pdf"

CREDIT_PDF = (
    DATA_DIR /
    "cfpb_ymyg_want-credit-to-work-for-you_booklet_print.pdf"
)

# Document chunking configuration
CHUNK_SIZE = 1000
CHUNK_OVERLAP = 150

# Embedding configuration
EMBEDDING_MODEL = "sentence-transformers/all-MiniLM-L6-v2"

# ChromaDB collection
COLLECTION_NAME = "finguide_documents"

# Retrieval configuration
TOP_K = 10

# LLM configuration
LLM_MODEL = "gemini-3.5-flash-lite"