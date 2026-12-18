from app.config import Settings
from app.database_url import async_database_url, migration_database_url
from sqlalchemy.ext.asyncio import create_async_engine


def test_neon_pooled_database_url_uses_asyncpg_and_ssl() -> None:
    converted = async_database_url(
        "postgresql://app:not-a-real-password@ep-example-pooler.region.aws.neon.tech/app"
        "?sslmode=require"
    )

    assert converted.startswith("postgresql+asyncpg://app:not-a-real-password@")
    assert "ep-example-pooler.region.aws.neon.tech" in converted
    assert "ssl=require" in converted
    assert "sslmode" not in converted


async def test_asyncpg_url_removes_channel_binding_and_preserves_ssl() -> None:
    converted = async_database_url(
        "postgresql://app:not-a-real-password@ep-example-pooler.region.aws.neon.tech/app"
        "?channel_binding=require&sslmode=require"
    )
    engine = create_async_engine(converted)
    try:
        assert engine.url.drivername == "postgresql+asyncpg"
        assert "channel_binding" not in engine.url.query
        assert engine.url.query["ssl"] == "require"
    finally:
        await engine.dispose()


def test_direct_neon_migration_url_is_selected_and_normalized() -> None:
    settings = Settings(
        database_url="postgresql://app:not-a-real-password@ep-example-pooler.region.aws.neon.tech/app?sslmode=require",
        migration_database_url="postgresql://app:not-a-real-password@ep-example.region.aws.neon.tech/app?sslmode=require",
    )

    selected = migration_database_url(settings, environ={})
    converted = async_database_url(selected)

    assert "ep-example.region.aws.neon.tech" in converted
    assert "pooler" not in converted
    assert converted.startswith("postgresql+asyncpg://")
    assert "ssl=require" in converted


def test_migration_url_removes_channel_binding_and_preserves_ssl() -> None:
    settings = Settings(
        database_url="postgresql://app:not-a-real-password@pooled.example/app",
        migration_database_url=(
            "postgresql://app:not-a-real-password@direct.example/app"
            "?channel_binding=require&sslmode=require"
        ),
    )

    converted = async_database_url(migration_database_url(settings, environ={}))

    assert converted.startswith("postgresql+asyncpg://")
    assert "direct.example" in converted
    assert "channel_binding" not in converted
    assert "ssl=require" in converted


def test_migration_environment_override_takes_precedence() -> None:
    settings = Settings(
        database_url="postgresql://app:not-a-real-password@pooled.example/app",
        migration_database_url="postgresql://app:not-a-real-password@configured-direct.example/app",
    )

    selected = migration_database_url(
        settings,
        environ={"MIGRATION_DATABASE_URL": "postgresql://app:not-a-real-password@override-direct.example/app"},
    )

    assert "override-direct.example" in selected


def test_migrations_fall_back_to_application_url_when_direct_url_is_unset() -> None:
    settings = Settings(database_url="postgresql://app:not-a-real-password@pooled.example/app")

    assert migration_database_url(settings, environ={}) == settings.database_url
