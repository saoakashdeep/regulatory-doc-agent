from google import genai

from backend.config import GEMINI_API_KEY, GEMINI_EMBEDDING_MODEL


class Embedder:
    def __init__(self) -> None:
        self.client = genai.Client(api_key=GEMINI_API_KEY)

    def embed_texts(self, texts: list[str]) -> list[list[float]]:
        if not texts:
            return []

        embeddings: list[list[float]] = []
        batch_size = 100
        for start in range(0, len(texts), batch_size):
            batch = texts[start : start + batch_size]
            response = self.client.models.embed_content(
                model=GEMINI_EMBEDDING_MODEL,
                contents=batch,
            )
            for embedding in response.embeddings:
                embeddings.append(list(embedding.values))
        return embeddings

    def embed_text(self, text: str) -> list[float]:
        return self.embed_texts([text])[0]
