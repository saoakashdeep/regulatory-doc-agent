import math
from typing import Optional

from backend.config import SIMILARITY_THRESHOLD
from backend.schemas.models import AlignedPair, AlignmentResult, DocumentChunk
from backend.services.embedder import Embedder
from backend.services.vector_store import VectorStore


def _cosine_similarity(a: list[float], b: list[float]) -> float:
    dot = sum(x * y for x, y in zip(a, b))
    norm_a = math.sqrt(sum(x * x for x in a))
    norm_b = math.sqrt(sum(y * y for y in b))
    if norm_a == 0 or norm_b == 0:
        return 0.0
    return dot / (norm_a * norm_b)


class AlignmentService:
    def __init__(self, vector_store: Optional[VectorStore] = None) -> None:
        self.vector_store = vector_store or VectorStore()
        self.embedder = self.vector_store.embedder

    def align_years(self, previous_year: int, current_year: int) -> AlignmentResult:
        old_chunks = self.vector_store.get_chunks_for_year(previous_year)
        new_chunks = self.vector_store.get_chunks_for_year(current_year)

        if not old_chunks or not new_chunks:
            return AlignmentResult(matched_pairs=[], additions=new_chunks, removals=old_chunks)

        old_embeddings = self.embedder.embed_texts([chunk.text for chunk in old_chunks])
        new_embeddings = self.embedder.embed_texts([chunk.text for chunk in new_chunks])

        matched_pairs: list[AlignedPair] = []
        matched_old_ids: set[str] = set()
        matched_new_ids: set[str] = set()

        for new_index, new_chunk in enumerate(new_chunks):
            best_similarity = 0.0
            best_old_index = -1
            for old_index, old_chunk in enumerate(old_chunks):
                similarity = _cosine_similarity(new_embeddings[new_index], old_embeddings[old_index])
                if similarity > best_similarity:
                    best_similarity = similarity
                    best_old_index = old_index

            if best_old_index >= 0 and best_similarity >= SIMILARITY_THRESHOLD:
                old_chunk = old_chunks[best_old_index]
                matched_pairs.append(
                    AlignedPair(
                        old_chunk=old_chunk,
                        new_chunk=new_chunk,
                        similarity=round(best_similarity, 4),
                    )
                )
                matched_old_ids.add(old_chunk.id)
                matched_new_ids.add(new_chunk.id)

        additions = [chunk for chunk in new_chunks if chunk.id not in matched_new_ids]
        removals = [chunk for chunk in old_chunks if chunk.id not in matched_old_ids]

        return AlignmentResult(
            matched_pairs=matched_pairs,
            additions=additions,
            removals=removals,
        )
