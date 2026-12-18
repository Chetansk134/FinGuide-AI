
from pathlib import Path

from pypdf import PdfReader
from langchain_core.documents import Document
from langchain_text_splitters import RecursiveCharacterTextSplitter

from src.config import (
    DEBT_PDF,
    CREDIT_PDF,
    CHUNK_SIZE,
    CHUNK_OVERLAP
)


class DocumentProcessor:

    def __init__(self):

        self.pdf_files = [
            DEBT_PDF,
            CREDIT_PDF
        ]

        self.text_splitter = RecursiveCharacterTextSplitter(
            chunk_size=CHUNK_SIZE,
            chunk_overlap=CHUNK_OVERLAP,
            separators=["\n\n", "\n", ". ", " ", ""]
        )

    def load_pdf(self, pdf_path: Path):
        """
        Load a PDF and extract text page by page.

        Each extracted page becomes a LangChain Document
        with source and page metadata.
        """

        if not isinstance(pdf_path, Path):
            raise TypeError("PDF path must be a pathlib Path object.")

        if not pdf_path.exists():
            raise FileNotFoundError(
                f"PDF file not found: {pdf_path}"
            )

        if not pdf_path.is_file():
            raise ValueError(
                f"Provided PDF path is not a file: {pdf_path}"
            )

        try:
            reader = PdfReader(str(pdf_path))

            if reader.is_encrypted:
                raise ValueError(
                    f"Encrypted PDF files are not supported: {pdf_path.name}"
                )

        except Exception as error:
            if isinstance(error, ValueError):
                raise

            raise RuntimeError(
                f"Failed to read PDF '{pdf_path.name}': {error}"
            ) from error

        documents = []

        total_pages = len(reader.pages)

        for page_number, page in enumerate(reader.pages, start=1):

            try:
                page_text = page.extract_text() or ""

            except Exception as error:
                raise RuntimeError(
                    f"Failed to extract text from "
                    f"page {page_number} of '{pdf_path.name}': {error}"
                ) from error

            page_text = page_text.strip()

            if not page_text:
                continue

            document = Document(
                page_content=page_text,
                metadata={
                    "source": pdf_path.name,
                    "page": page_number,
                    "total_pages": total_pages
                }
            )

            documents.append(document)

        print(f"\nDocument: {pdf_path.name}")
        print(f"Total PDF pages: {total_pages}")
        print(
            f"Pages containing extractable text: {len(documents)}"
        )

        return documents

    def load_all_documents(self):
        """
        Load all configured PDF documents.
        """

        all_documents = []

        for pdf_path in self.pdf_files:

            documents = self.load_pdf(pdf_path)

            all_documents.extend(documents)

        if not all_documents:
            raise ValueError(
                "No extractable text was found in the PDF documents."
            )

        return all_documents

    def split_documents(self, documents):
        """
        Split extracted documents into smaller chunks.

        LangChain preserves the original document metadata
        in the generated chunks.
        """

        if not isinstance(documents, list) or not documents:
            raise ValueError(
                "Documents list cannot be empty."
            )

        if not all(
            isinstance(document, Document)
            for document in documents
        ):
            raise TypeError(
                "All items must be LangChain Document objects."
            )

        chunks = self.text_splitter.split_documents(documents)

        if not chunks:
            raise ValueError(
                "Text splitting did not generate any chunks."
            )

        print("\n========== CHUNKING RESULTS ==========")
        print(f"Total pages loaded: {len(documents)}")
        print(f"Total chunks generated: {len(chunks)}")

        return chunks

    def process_documents(self):
        """
        Execute the complete PDF processing pipeline.
        """

        documents = self.load_all_documents()

        chunks = self.split_documents(documents)

        return chunks


if __name__ == "__main__":

    processor = DocumentProcessor()

    chunks = processor.process_documents()

    print("\n========== SAMPLE CHUNKS ==========")

    for index, chunk in enumerate(chunks[:3], start=1):

        print(f"\nChunk {index}")
        print("Source:", chunk.metadata["source"])
        print("Page:", chunk.metadata["page"])
        print("Content:")
        print(chunk.page_content[:500])
        print("-" * 60)
