
from sentence_transformers import CrossEncoder


class Reranker:

    def __init__(
        self,
        model_name="cross-encoder/ms-marco-MiniLM-L-6-v2"
    ):

        if not isinstance(model_name, str) or not model_name.strip():
            raise ValueError("Model name must be a non-empty string.")

        print("Loading reranker model...")

        try:
            self.model = CrossEncoder(model_name)

        except Exception as error:
            raise RuntimeError(
                f"Failed to load reranker model: {error}"
            ) from error

        print("Reranker model loaded successfully.")

    def rerank(self, query, results, top_k=3):
        """
        Rerank retrieved chunks using a Cross-Encoder.
        """

        if not isinstance(query, str) or not query.strip():
            raise ValueError("Query must be a non-empty string.")

        if not isinstance(results, list):
            raise TypeError("Results must be a list.")

        if not isinstance(top_k, int) or isinstance(top_k, bool):
            raise ValueError("top_k must be an integer.")

        if top_k <= 0:
            raise ValueError("top_k must be greater than zero.")

        if not results:
            return []

        for result in results:
            if not isinstance(result, dict):
                raise ValueError("Each result must be a dictionary.")

            chunk = result.get("chunk")

            if not isinstance(chunk, dict):
                raise ValueError("Each result must contain a chunk.")

            if not isinstance(chunk.get("text"), str) or not chunk["text"].strip():
                raise ValueError("Each chunk must contain valid text.")

        pairs = [
            [query.strip(), result["chunk"]["text"]]
            for result in results
        ]

        try:
            scores = self.model.predict(pairs)

        except Exception as error:
            raise RuntimeError(
                f"Reranking failed: {error}"
            ) from error

        if len(scores) != len(results):
            raise RuntimeError("Reranker returned an unexpected number of scores.")

        reranked = []

        for result, score in zip(results, scores):

            item = result.copy()
            item["reranker_score"] = float(score)

            reranked.append(item)

        reranked.sort(
            key=lambda x: x["reranker_score"],
            reverse=True
        )

        return reranked[:top_k]
