
from functools import lru_cache

from langchain_huggingface import HuggingFaceEmbeddings

from src.config import EMBEDDING_MODEL


@lru_cache(maxsize=1)
def get_embedding_model():
    """
    Load and cache the Hugging Face embedding model.

    CPU is used for embedding generation.
    Normalized embeddings help maintain consistent vector magnitudes.
    """

    try:
        embeddings = HuggingFaceEmbeddings(
            model_name=EMBEDDING_MODEL,
            model_kwargs={
                "device": "cpu"
            },
            encode_kwargs={
                "normalize_embeddings": True,
                "batch_size": 16
            }
        )

        return embeddings

    except Exception as error:
        raise RuntimeError(
            f"Failed to initialize embedding model "
            f"'{EMBEDDING_MODEL}': {error}"
        ) from error


def generate_embedding(text):
    """
    Generate an embedding vector for the supplied text.
    """

    if not isinstance(text, str) or not text.strip():
        raise ValueError("Input text cannot be empty.")

    embedding_model = get_embedding_model()

    vector = embedding_model.embed_query(text.strip())

    if not vector:
        raise RuntimeError("Embedding generation returned an empty vector.")

    return vector


if __name__ == "__main__":

    sample_text = "How can I manage my debt?"

    vector = generate_embedding(sample_text)

    print("\nEmbedding generated successfully!")
    print("Model:", EMBEDDING_MODEL)
    print("Vector dimensions:", len(vector))
    print("First 10 values:", vector[:10])
