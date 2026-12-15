
from pathlib import Path
import json
import faiss
from sentence_transformers import SentenceTransformer

# Project directory
BASE_DIR = Path(__file__).resolve().parents[2]
VECTOR_DIR = BASE_DIR / "rag" / "vector_store"

# Load embedding model
model = SentenceTransformer("all-MiniLM-L6-v2")

# Load FAISS index
index = faiss.read_index(
    str(VECTOR_DIR / "supplier_contract.index")
)

# Load original text chunks
with open(VECTOR_DIR / "chunks.json", "r", encoding="utf-8") as file:
    chunks = json.load(file)



def search_documents(question, top_k=3):

    # Convert question into an embedding
    question_embedding = model.encode(
        [question],
        convert_to_numpy=True,
        normalize_embeddings=True
    )

    # Search FAISS index
    scores, indices = index.search(question_embedding, top_k)

    print("\nQuestion:", question)
    print("\nRetrieved chunk indices:", indices)

    # Display retrieved chunks
    for score, idx in zip(scores[0], indices[0]):
        if idx != -1:
            print("\nChunk index:", idx)
            print("Similarity score:", round(float(score), 4))
            print(chunks[idx])
            print("-" * 60)

if __name__ == "__main__":

    question = "How many days does the supplier have to replace defective products?"
    search_documents(question, top_k=9)
