
from src.vector_store import get_vector_store
from src.config import TOP_K


def search_documents(question, k=TOP_K):
    """
    Retrieve relevant document chunks from the vector database.

    Returns:
        List of (Document, distance) tuples.
        Lower distance generally indicates greater similarity.
    """

    if not isinstance(question, str) or not question.strip():
        raise ValueError("Question cannot be empty.")

    if isinstance(k, bool) or not isinstance(k, int) or k <= 0:
        raise ValueError("k must be a positive integer.")

    vector_store = get_vector_store()

    results = vector_store.similarity_search_with_score(
        query=question.strip(),
        k=k
    )

    return results


def display_results(question):
    """
    Retrieve and display document search results for debugging.
    """

    results = search_documents(question)

    print("\n========== SEMANTIC SEARCH ==========")
    print("Question:", question)
    print("Retrieved chunks:", len(results))

    if not results:
        print("\nNo matching documents were found.")
        return

    for index, (document, score) in enumerate(results, start=1):

        source = document.metadata.get("source", "Unknown")
        page = document.metadata.get("page", "Unknown")

        print(f"\nResult {index}")
        print("Source:", source)
        print("Page:", page)
        print("Distance score:", round(float(score), 4))

        print("\nContent:")
        print(document.page_content)

        print("-" * 70)


if __name__ == "__main__":

    questions = [
        "How can I manage my debt?",
        "What is a credit report?",
        "How can I dispute incorrect information on my credit report?"
    ]

    for question in questions:
        display_results(question)
