
class HybridRetriever:

    def __init__(self, vector_store, bm25_retriever):
        self.vector_store = vector_store
        self.bm25_retriever = bm25_retriever

    def search(self, query_embedding, query, top_k=5):
        """
        Combine FAISS semantic retrieval and BM25 keyword retrieval.
        Uses unique chunk identification across documents.
        """

        if not isinstance(top_k, int) or isinstance(top_k, bool) or top_k <= 0:
            raise ValueError("top_k must be a positive integer.")

        if not isinstance(query, str) or not query.strip():
            raise ValueError("Query cannot be empty.")

        faiss_results = self.vector_store.search(
            query_embedding,
            top_k=top_k
        )

        bm25_results = self.bm25_retriever.search(
            query,
            top_k=top_k
        )

        combined = {}

        def get_chunk_key(chunk):
            return (
                chunk.get("source", ""),
                chunk.get("page", 0),
                chunk.get("chunk_id", 0)
            )

        # Add FAISS results
        for result in faiss_results:
            chunk = result["chunk"]
            key = get_chunk_key(chunk)

            combined[key] = {
                "chunk": chunk,
                "faiss_score": float(result["score"]),
                "bm25_score": 0.0
            }

        # Add BM25 results
        for result in bm25_results:
            chunk = result["chunk"]
            key = get_chunk_key(chunk)

            if key not in combined:
                combined[key] = {
                    "chunk": chunk,
                    "faiss_score": 0.0,
                    "bm25_score": float(result["score"])
                }
            else:
                combined[key]["bm25_score"] = float(result["score"])

        if not combined:
            return []

        faiss_scores = [
            item["faiss_score"]
            for item in combined.values()
        ]

        bm25_scores = [
            item["bm25_score"]
            for item in combined.values()
        ]

        max_faiss = max(faiss_scores)
        max_bm25 = max(bm25_scores)

        # Normalize scores and calculate hybrid score
        for item in combined.values():

            normalized_faiss = (
                item["faiss_score"] / max_faiss
                if max_faiss > 0 else 0.0
            )

            normalized_bm25 = (
                item["bm25_score"] / max_bm25
                if max_bm25 > 0 else 0.0
            )

            item["hybrid_score"] = (
                0.6 * normalized_faiss
                + 0.4 * normalized_bm25
            )

        results = sorted(
            combined.values(),
            key=lambda x: x["hybrid_score"],
            reverse=True
        )

        return results[:top_k]
