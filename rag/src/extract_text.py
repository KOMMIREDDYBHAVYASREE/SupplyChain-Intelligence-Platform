from pathlib import Path
from pypdf import PdfReader

# Find the main project folder
BASE_DIR = Path(__file__).resolve().parents[2]

# Locate the supplier contract
PDF_PATH = BASE_DIR / "rag" / "documents" / "supplier_contract_ABC.pdf"

# Read the PDF
reader = PdfReader(PDF_PATH)

# Extract text from all pages
contract_text = ""

for page in reader.pages:
    text = page.extract_text()

    if text:
        contract_text += text + "\n"

# Display extracted text
print("SUPPLIER CONTRACT TEXT")
print("----------------------")
print(contract_text)

# Save extracted text
OUTPUT_PATH = BASE_DIR / "rag" / "documents" / "supplier_contract.txt"

OUTPUT_PATH.write_text(contract_text, encoding="utf-8")

print("\nText extracted successfully!")
print(f"Saved at: {OUTPUT_PATH}")