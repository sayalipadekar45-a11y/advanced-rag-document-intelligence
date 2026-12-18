
import faiss
import numpy as np


class FAISSVectorStore:

    def __init__(self, dimension):

        if not isinstance(dimension, int) or isinstance(dimension, bool):
            raise ValueError("Dimension must be an integer.")

        if dimension <= 0:
            raise ValueError("Dimension must be greater than zero.")

        self.dimension = dimension

        # Inner Product for cosine similarity
        # when embeddings are normalized.
        self.index = faiss.IndexFlatIP(dimension)

        self.chunks = []

    def add_documents(self, embeddings, chunks):
        """
        Add embeddings and corresponding chunks to FAISS.
        """

        if not chunks:
            raise ValueError("No chunks provided.")

        embeddings = np.asarray(
            embeddings,
            dtype="float32"
        )

        if embeddings.ndim != 2:
            raise ValueError(
                "Embeddings must be a 2D array."
            )

        if embeddings.shape[1] != self.dimension:
            raise ValueError(
                "Embedding dimension does not match vector store."
            )

        if embeddings.shape[0] != len(chunks):
            raise ValueError(
                "Number of embeddings must match number of chunks."
            )

        if not np.all(np.isfinite(embeddings)):
            raise ValueError(
                "Embeddings contain invalid numerical values."
            )

        if embeddings.shape[0] == 0:
            raise ValueError("No embeddings to add.")

        self.index.add(embeddings)

        self.chunks.extend(chunks)

    def search(self, query_embedding, top_k=5):
        """
        Search for the most similar chunks.
        """

        if not isinstance(top_k, int) or isinstance(top_k, bool):
            raise ValueError("top_k must be an integer.")

        if top_k <= 0:
            raise ValueError("top_k must be greater than zero.")

        if self.index.ntotal == 0:
            return []

        query_embedding = np.asarray(
            query_embedding,
            dtype="float32"
        )

        if query_embedding.ndim == 1:
            query_embedding = query_embedding.reshape(1, -1)

        if query_embedding.ndim != 2 or query_embedding.shape[0] != 1:
            raise ValueError(
                "Query embedding must contain exactly one vector."
            )

        if query_embedding.shape[1] != self.dimension:
            raise ValueError(
                "Query embedding dimension does not match vector store."
            )

        if not np.all(np.isfinite(query_embedding)):
            raise ValueError(
                "Query embedding contains invalid numerical values."
            )

        scores, indices = self.index.search(
            query_embedding,
            min(top_k, self.index.ntotal)
        )

        results = []

        for score, index in zip(scores[0], indices[0]):

            if index == -1:
                continue

            results.append({
                "score": float(score),
                "chunk": self.chunks[index]
            })

        return results
