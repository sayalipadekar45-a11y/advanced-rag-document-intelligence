
from rank_bm25 import BM25Okapi


class BM25Retriever:

    def __init__(self, chunks):

        if not isinstance(chunks, list) or not chunks:
            raise ValueError("Chunks must be a non-empty list.")

        for chunk in chunks:
            if not isinstance(chunk, dict):
                raise ValueError("Each chunk must be a dictionary.")

            if not isinstance(chunk.get("text"), str):
                raise ValueError("Each chunk must contain valid text.")

            if not chunk["text"].strip():
                raise ValueError("Chunk text cannot be empty.")

        self.chunks = chunks

        tokenized_documents = [
            chunk["text"].lower().split()
            for chunk in chunks
        ]

        self.bm25 = BM25Okapi(tokenized_documents)

    def search(self, query, top_k=5):
        """
        Search chunks using BM25 keyword matching.
        """

        if not isinstance(query, str) or not query.strip():
            raise ValueError("Query must be a non-empty string.")

        if not isinstance(top_k, int) or isinstance(top_k, bool):
            raise ValueError("top_k must be an integer.")

        if top_k <= 0:
            raise ValueError("top_k must be greater than zero.")

        tokenized_query = query.lower().split()

        if not tokenized_query:
            return []

        scores = self.bm25.get_scores(tokenized_query)

        ranked_indices = sorted(
            range(len(scores)),
            key=lambda i: scores[i],
            reverse=True
        )[:top_k]

        results = []

        for index in ranked_indices:

            results.append({
                "score": float(scores[index]),
                "chunk": self.chunks[index]
            })

        return results
