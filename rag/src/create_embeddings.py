
from pathlib import Path
import json
import faiss
from sentence_transformers import SentenceTransformer
from langchain_text_splitters import RecursiveCharacterTextSplitter

# Project directory
BASE_DIR = Path(__file__).resolve().parents[2]

# File paths
TEXT_PATH = BASE_DIR / "rag" / "documents" / "supplier_contract.txt"
VECTOR_DIR = BASE_DIR / "rag" / "vector_store"

VECTOR_DIR.mkdir(parents=True, exist_ok=True)

# Read contract text
contract_text = TEXT_PATH.read_text(encoding="cp1252")

# Split into chunks
splitter = RecursiveCharacterTextSplitter(
    chunk_size=500,
    chunk_overlap=50
)

chunks = splitter.split_text(contract_text)

print("Total chunks:", len(chunks))

# Load embedding model
print("Loading embedding model...")

model = SentenceTransformer("all-MiniLM-L6-v2")

# Convert chunks into embeddings
embeddings = model.encode(
    chunks,
    convert_to_numpy=True,
    normalize_embeddings=True
)

print("Embeddings generated!")
print("Embedding shape:", embeddings.shape)

# Create FAISS index
dimension = embeddings.shape[1]

index = faiss.IndexFlatIP(dimension)

index.add(embeddings)

# Save FAISS index
faiss.write_index(
    index,
    str(VECTOR_DIR / "supplier_contract.index")
)

# Save original chunks
with open(VECTOR_DIR / "chunks.json", "w", encoding="utf-8") as file:
    json.dump(chunks, file, indent=4, ensure_ascii=False)

print("FAISS index saved successfully!")
print("Total vectors stored:", index.ntotal)
