import numpy as np
from sentence_transformers import SentenceTransformer

_embedding_generator: "EmbeddingGenerator | None" = None


class EmbeddingGenerator:
    def __init__(self) -> None:
        self.model = SentenceTransformer("all-MiniLM-L6-v2")

    def generate(self, texts: list[str]) -> np.ndarray:
        if not texts:
            return np.array([], dtype=np.float32).reshape(0, 384)
        embeddings = self.model.encode(
            texts,
            batch_size=128,
            normalize_embeddings=True,
            show_progress_bar=False,
            convert_to_numpy=True,
        )
        return embeddings.astype(np.float32)


def get_embedding_generator() -> EmbeddingGenerator:
    global _embedding_generator
    if _embedding_generator is None:
        _embedding_generator = EmbeddingGenerator()
    return _embedding_generator
