
from pathlib import Path
import os
import json
import faiss

from dotenv import load_dotenv
from groq import Groq
from sentence_transformers import SentenceTransformer


# ----------------------------------
# 1. Project directory
# ----------------------------------

BASE_DIR = Path(__file__).resolve().parents[2]


# ----------------------------------
# 2. Load environment variables
# ----------------------------------

load_dotenv(BASE_DIR / ".env")

GROQ_API_KEY = os.getenv("GROQ_API_KEY")

if not GROQ_API_KEY:
    raise ValueError("GROQ_API_KEY not found in .env file")

client = Groq(api_key=GROQ_API_KEY)


# ----------------------------------
# 3. Load embedding model
# ----------------------------------

embedding_model = SentenceTransformer("all-MiniLM-L6-v2")


# ----------------------------------
# 4. Load FAISS vector database
# ----------------------------------

VECTOR_DIR = BASE_DIR / "rag" / "vector_store"

index = faiss.read_index(
    str(VECTOR_DIR / "supplier_contract.index")
)

# Load stored document chunks
with open(
    VECTOR_DIR / "chunks.json",
    "r",
    encoding="utf-8"
) as file:
    chunks = json.load(file)


# ----------------------------------
# 5. RAG Question Answering Function
# ----------------------------------

def ask_question(question):

    # Step 1: Convert user question into an embedding
    question_embedding = embedding_model.encode(
        [question],
        convert_to_numpy=True,
        normalize_embeddings=True
    )

    # Step 2: Search for relevant document chunks
    scores, indices = index.search(question_embedding, 4)

    relevant_chunks = []

    for idx in indices[0]:
        if idx != -1:
            relevant_chunks.append(chunks[idx])

    # Step 3: Display retrieved information (debugging)
    print("\nRetrieved contract information:")

    for chunk in relevant_chunks:
        print(chunk)
        print("-" * 50)

    # Step 4: Combine retrieved chunks into context
    context = "\n\n".join(relevant_chunks)
    print("\nDEBUG CHECK:")
    print("15-day clause found:", "within 15 days of delivery" in context.lower())
    print("\nFULL CONTEXT:")
    print(context)

    if "within 15 days of delivery" in context.lower():
        print("\nDEBUG CHECK: 15-day replacement clause FOUND")
    else:
        print("\nDEBUG CHECK: 15-day replacement clause NOT FOUND")
    print("\n========== DEBUG CONTEXT ==========")
    print(repr(context))
    print("===================================")
    # Step 5: Prepare prompt for the LLM
    
    prompt = f"""
    You are a supplier contract question-answering assistant.

    Answer the user's question using ONLY the contract information
    provided below.

    Important instructions:
    1. Read all the provided contract information carefully.
    2. If the answer is explicitly present, give that answer.
    3. If the contract mentions a number of days, report that
       exact number.
    4. Never say information is missing when it is present.
    5. Do not invent or assume information.
    6. If the answer is genuinely unavailable, say that
       the contract does not specify it.
    7. Keep your answer concise.

    CONTRACT INFORMATION:
    {context}

    USER QUESTION:
    {question}

    ANSWER:
    """

    # Step 6: Send context and question to Groq
    response = client.chat.completions.create(
        model="openai/gpt-oss-20b",
        messages=[
            {
                "role": "system",
                "content": (
                    "You answer questions about supplier contracts. "
                    "Use only the supplied contract context. "
                    "Report explicitly stated terms accurately."
                )
            },
            {
                "role": "user",
                "content": prompt
            }
        ],
        temperature=0.0
    )

    # Step 7: Return the generated answer
    return response.choices[0].message.content


# ----------------------------------
# 6. Test the RAG system
# ----------------------------------

if __name__ == "__main__":

    question = "How many days does the supplier have to replace defective products?"

    answer = ask_question(question)

    print("\nUSER QUESTION:")
    print(question)

    print("\nAI ANSWER:")
    print(answer)
