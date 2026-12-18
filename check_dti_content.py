
from pypdf import PdfReader
from src.config import DEBT_PDF, CREDIT_PDF

terms = [
    "debt-to-income",
    "debt to income",
    "DTI",
    "income ratio",
    "monthly debt",
    "gross monthly income"
]

for pdf_path in [DEBT_PDF, CREDIT_PDF]:
    print(f"\n========== {pdf_path.name} ==========")
    reader = PdfReader(str(pdf_path))

    for page_number, page in enumerate(reader.pages, start=1):
        page_text = page.extract_text() or ""

        matches = [
            term for term in terms
            if term.lower() in page_text.lower()
        ]

        if matches:
            print(f"\nPage {page_number} | Matches: {matches}")
            print(page_text[:2000])
