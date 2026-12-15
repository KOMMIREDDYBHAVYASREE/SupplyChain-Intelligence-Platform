from pathlib import Path
from langchain_text_splitters import RecursiveCharacterTextSplitter

BASE_DIR = Path(__file__).resolve().parents[2]

TEXT_PATH = BASE_DIR / "rag" / "documents" / "supplier_contract_ABC.pdf"

# Read extracted contract text
contract_text = TEXT_PATH.read_text(encoding="cp1252")

# Create text splitter
text_splitter = RecursiveCharacterTextSplitter(
    chunk_size=500,
    chunk_overlap=50
)

# Split contract into chunks
chunks = text_splitter.split_text(contract_text)

print("Total chunks:", len(chunks))

# Display each chunk
for i, chunk in enumerate(chunks):
    print(f"\n--- CHUNK {i + 1} ---")
    print(chunk)