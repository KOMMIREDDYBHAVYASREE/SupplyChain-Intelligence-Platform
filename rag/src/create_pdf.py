from pathlib import Path
from reportlab.lib.pagesizes import A4
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer
from reportlab.lib.styles import getSampleStyleSheet
from reportlab.lib.units import inch
from xml.sax.saxutils import escape

BASE_DIR = Path(__file__).resolve().parents[2]

TEXT_PATH = BASE_DIR / "rag" / "documents" / "supplier_contract_ABC.pdf"
PDF_PATH = BASE_DIR / "rag" / "documents" / "supplier_contract_ABC.pdf"

# Read the existing contract
contract_text = TEXT_PATH.read_text(encoding="utf-8")

# Prepare PDF
document = SimpleDocTemplate(
    str(PDF_PATH),
    pagesize=A4
)

styles = getSampleStyleSheet()
story = []

for line in contract_text.splitlines():
    if line.strip():
        safe_line = escape(line.strip())
        story.append(Paragraph(safe_line, styles["Normal"]))
        story.append(Spacer(1, 0.12 * inch))

document.build(story)

print("PDF created successfully!")
print(PDF_PATH)