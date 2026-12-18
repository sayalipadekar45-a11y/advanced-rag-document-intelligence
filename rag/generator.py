
class AnswerGenerator:

    def __init__(self):

        print("Local extractive answer generator loaded.")

        # Minimum reranker score.
        # This is a configurable threshold, not a probability.
        self.min_relevance_score = -1.0

    def generate_answer(self, question, retrieved_chunks):
        """
        Generate an extractive answer using retrieved document chunks.
        """

        if not isinstance(question, str) or not question.strip():
            raise ValueError("Question must be a non-empty string.")

        if not isinstance(retrieved_chunks, list):
            raise TypeError("Retrieved chunks must be a list.")

        if not retrieved_chunks:
            return {
                "answer": (
                    "The uploaded documents do not contain enough "
                    "information to answer this question."
                ),
                "sources": []
            }

        for result in retrieved_chunks:

            if not isinstance(result, dict):
                raise ValueError("Each retrieved result must be a dictionary.")

            chunk = result.get("chunk")

            if not isinstance(chunk, dict):
                raise ValueError("Each result must contain a valid chunk.")

            if not isinstance(chunk.get("text"), str) or not chunk["text"].strip():
                raise ValueError("Retrieved chunk contains invalid text.")

        # Best retrieved result
        best_result = retrieved_chunks[0]
        best_chunk = best_result["chunk"]

        best_score = best_result.get("reranker_score")

        if best_score is not None:
            best_score = float(best_score)

            if best_score < self.min_relevance_score:
                return {
                    "answer": (
                        "The uploaded documents do not contain enough "
                        "relevant information to answer this question."
                    ),
                    "sources": []
                }

        source = best_chunk.get("source", "Unknown document")
        page = best_chunk.get("page", "Unknown")

        # Extractive answer: returns retrieved document text.
        answer = (
            "Based on the uploaded documents:\n\n"
            f"Source: {source}\n"
            f"Page: {page}\n\n"
            f"{best_chunk['text']}"
        )

        sources = []

        for result in retrieved_chunks:

            chunk = result["chunk"]

            sources.append({
                "document": chunk.get("source", "Unknown document"),
                "page": chunk.get("page", "Unknown"),
                "chunk_id": chunk.get("chunk_id", "Unknown"),
                "score": result.get(
                    "reranker_score",
                    result.get("hybrid_score", 0)
                )
            })

        return {
            "answer": answer,
            "sources": sources
        }
