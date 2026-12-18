from app.config import get_settings
from app.embeddings import LOCAL_DIMENSION, embedding_signature, local_embedding


def test_local_embedding_is_normalized_and_deterministic() -> None:
    first = local_embedding("Remote work policy and secure access")

    assert len(first) == LOCAL_DIMENSION
    assert first == local_embedding("Remote work policy and secure access")
    assert abs(sum(value * value for value in first) - 1) < 1e-6


def test_embedding_signature_tracks_hosted_model_and_endpoint(monkeypatch) -> None:
    settings = get_settings()
    monkeypatch.setattr(settings, "embedding_provider", "openai")
    monkeypatch.setattr(settings, "embedding_model", "embedding-model-a")
    monkeypatch.setattr(settings, "embedding_base_url", "https://provider.example/v1")
    first = embedding_signature()

    monkeypatch.setattr(settings, "embedding_model", "embedding-model-b")

    assert embedding_signature() != first
