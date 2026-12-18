
import hashlib

from langchain_chroma import Chroma

from src.config import VECTORSTORE_DIR, COLLECTION_NAME
from src.embeddings import get_embedding_model


def get_vector_store():
    """
    Initialize and return the persistent Chroma vector store.
    """

    VECTORSTORE_DIR.mkdir(
        parents=True,
        exist_ok=True
    )

    embedding_model = get_embedding_model()

    vector_store = Chroma(
        collection_name=COLLECTION_NAME,
        embedding_function=embedding_model,
        persist_directory=str(VECTORSTORE_DIR)
    )

    return vector_store


def generate_document_id(document):
    """
    Generate a deterministic SHA-256 ID using document
    source, page number, and content.
    """

    metadata = getattr(document, "metadata", None)

    if not isinstance(metadata, dict):
        raise ValueError("Document metadata must be a dictionary.")

    source = metadata.get("source")
    page = metadata.get("page")
    content = getattr(document, "page_content", None)

    if not isinstance(source, str) or not source.strip():
        raise ValueError("Document source metadata is missing.")

    if page is None or str(page).strip() == "":
        raise ValueError("Document page metadata is missing.")

    if not isinstance(content, str) or not content.strip():
        raise ValueError("Document content cannot be empty.")

    unique_text = (
        f"{source.strip()}|"
        f"{page}|"
        f"{content}"
    )

    return hashlib.sha256(
        unique_text.encode("utf-8")
    ).hexdigest()


def index_documents(chunks, batch_size=16):
    """
    Index document chunks in ChromaDB in batches.

    Deterministic IDs allow existing records with the same
    IDs to be updated instead of creating duplicate records.
    """

    if not chunks:
        raise ValueError("No document chunks found.")

    if (
        isinstance(batch_size, bool)
        or not isinstance(batch_size, int)
        or batch_size <= 0
    ):
        raise ValueError("batch_size must be a positive integer.")

    # Validate all documents and generate their IDs before
    # writing anything to the vector database.
    unique_chunks = {}

    for chunk in chunks:
        document_id = generate_document_id(chunk)

        # Remove duplicate chunks while preserving order.
        unique_chunks[document_id] = chunk

    ids = list(unique_chunks.keys())
    documents = list(unique_chunks.values())

    total = len(documents)

    vector_store = get_vector_store()

    print("\nStarting ChromaDB indexing...")
    print("Total input chunks:", len(chunks))
    print("Unique chunks:", total)

    for start in range(0, total, batch_size):

        end = min(start + batch_size, total)

        batch = documents[start:end]
        batch_ids = ids[start:end]

        vector_store.add_documents(
            documents=batch,
            ids=batch_ids
        )

        print(f"Indexed {end}/{total} chunks")

    print("\nIndexing completed successfully!")

    # Chroma's LangChain wrapper currently exposes the
    # underlying collection through this attribute.
    print(
        "Total records in ChromaDB:",
        vector_store._collection.count()
    )

    return vector_store


if __name__ == "__main__":

    from src.document_processor import DocumentProcessor

    processor = DocumentProcessor()

    chunks = processor.process_documents()

    index_documents(chunks)
