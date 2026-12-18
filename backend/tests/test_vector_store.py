from sqlalchemy import select
from sqlalchemy.dialects import postgresql

from app.config import get_settings
from app.document_service import ingest_document
from app.embeddings import LOCAL_DIMENSION, embedding_signature, local_embedding
from app.models import DocumentChunk
from app.vector_store import VectorStore


def test_postgres_vector_search_compiles_cosine_distance_ordering() -> None:
    statement = select(DocumentChunk).order_by(
        DocumentChunk.embedding.cosine_distance(local_embedding("remote work"))
    ).limit(5)

    sql = str(statement.compile(dialect=postgresql.dialect()))

    assert "document_chunks.embedding <=>" in sql
    assert "LIMIT" in sql


async def test_pgvector_repository_search_returns_metadata_and_similarity(
    db_session, tmp_path, monkeypatch
) -> None:
    monkeypatch.setattr(get_settings(), "upload_dir", str(tmp_path))
    document = await ingest_document(
        db_session,
        "Remote Work Policy.txt",
        "text/plain",
        b"Employees may work remotely three days each week with manager approval.",
    )

    results = await VectorStore().search(
        db_session,
        local_embedding("remote work policy"),
        embedding_signature(),
        limit=1,
    )

    assert results
    assert results[0]["payload"]["filename"] == document.filename
    assert results[0]["payload"]["document_id"] == document.id
    assert results[0]["payload"]["metadata"]["chunk_index"] == 0
    assert results[0]["score"] > 0.0


async def test_document_chunks_keep_embedding_dimension(db_session, tmp_path, monkeypatch) -> None:
    monkeypatch.setattr(get_settings(), "upload_dir", str(tmp_path))
    await ingest_document(
        db_session,
        "Dimension.txt",
        "text/plain",
        b"Local document embeddings must remain three hundred eighty-four dimensional.",
    )
    chunk = await db_session.scalar(select(DocumentChunk))

    assert chunk is not None
    assert len(chunk.embedding) == LOCAL_DIMENSION
    assert chunk.embedding_signature == embedding_signature()
