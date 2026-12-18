import math

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models import Document, DocumentChunk


class VectorStore:
    async def search(
        self,
        session: AsyncSession,
        vector: list[float],
        signature: str,
        limit: int = 6,
    ) -> list[dict]:
        statement = (
            select(DocumentChunk, Document.filename)
            .join(Document, Document.id == DocumentChunk.document_id)
            .where(
                DocumentChunk.embedding_signature == signature,
                DocumentChunk.embedding.is_not(None),
            )
        )
        if session.bind is not None and session.bind.dialect.name == "postgresql":
            distance = DocumentChunk.embedding.cosine_distance(vector)
            rows = (
                await session.execute(
                    select(DocumentChunk, Document.filename, distance)
                    .join(Document, Document.id == DocumentChunk.document_id)
                    .where(
                        DocumentChunk.embedding_signature == signature,
                        DocumentChunk.embedding.is_not(None),
                    )
                    .order_by(distance)
                    .limit(limit)
                )
            ).all()
            return [
                {
                    "id": chunk.vector_id,
                    "score": (1.0 - float(distance_value)) / 2 + 0.5,
                    "payload": self._payload(chunk, filename),
                }
                for chunk, filename, distance_value in rows
            ]

        rows = (await session.execute(statement)).all()
        scored = [
            (
                self._cosine_similarity(vector, chunk.embedding),
                chunk,
                filename,
            )
            for chunk, filename in rows
            if chunk.embedding is not None and len(chunk.embedding) == len(vector)
        ]
        scored.sort(key=lambda row: row[0], reverse=True)
        return [
            {
                "id": chunk.vector_id,
                "score": (score + 1.0) / 2,
                "payload": self._payload(chunk, filename),
            }
            for score, chunk, filename in scored[:limit]
        ]

    @staticmethod
    def _cosine_similarity(left: list[float], right: list[float]) -> float:
        magnitude_left = math.sqrt(sum(value * value for value in left))
        magnitude_right = math.sqrt(sum(value * value for value in right))
        if not magnitude_left or not magnitude_right:
            return 0.0
        return sum(a * b for a, b in zip(left, right)) / (magnitude_left * magnitude_right)

    @staticmethod
    def _payload(chunk: DocumentChunk, filename: str) -> dict:
        return {
            "document_id": chunk.document_id,
            "filename": filename,
            "page_number": chunk.page_number,
            "chunk_index": chunk.chunk_index,
            "content": chunk.content,
            "metadata": chunk.metadata_json or {},
        }
def get_vector_store() -> VectorStore:
    return VectorStore()
