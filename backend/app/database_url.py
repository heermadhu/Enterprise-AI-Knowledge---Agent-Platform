import os
from collections.abc import Mapping

from sqlalchemy.engine import make_url

from app.config import Settings


def async_database_url(url: str) -> str:
    parsed = make_url(url)
    if parsed.drivername in {"postgres", "postgresql"} or parsed.drivername.startswith(
        "postgresql+"
    ):
        parsed = parsed.set(drivername="postgresql+asyncpg")

    query = dict(parsed.query)
    query.pop("channel_binding", None)
    sslmode = query.pop("sslmode", None)
    if sslmode is not None:
        query.setdefault("ssl", sslmode)
    return parsed.set(query=query).render_as_string(hide_password=False)


def migration_database_url(
    settings: Settings, environ: Mapping[str, str] | None = None
) -> str:
    environment = os.environ if environ is None else environ
    return (
        environment.get("MIGRATION_DATABASE_URL")
        or settings.migration_database_url
        or settings.database_url
    )
