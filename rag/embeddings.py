
from sentence_transformers import SentenceTransformer


class EmbeddingModel:

    def __init__(self, model_name="all-MiniLM-L6-v2"):

        if not isinstance(model_name, str) or not model_name.strip():
            raise ValueError("Model name must be a non-empty string.")

        print("Loading embedding model...")

        try:
            self.model = SentenceTransformer(model_name)

        except Exception as error:
            raise RuntimeError(
                f"Failed to load embedding model: {error}"
            ) from error

        print("Embedding model loaded successfully.")

    def encode(self, texts):
        """
        Convert text into normalized numerical vectors.
        """

        if isinstance(texts, str):
            texts = [texts]

        if not isinstance(texts, (list, tuple)):
            raise TypeError("texts must be a string, list or tuple.")

        if not texts:
            raise ValueError("Cannot generate embeddings for empty input.")

        if not all(
            isinstance(text, str) and text.strip()
            for text in texts
        ):
            raise ValueError(
                "All input texts must be non-empty strings."
            )

        try:
            embeddings = self.model.encode(
                list(texts),
                convert_to_numpy=True,
                normalize_embeddings=True
            )

        except Exception as error:
            raise RuntimeError(
                f"Failed to generate embeddings: {error}"
            ) from error

        return embeddings
