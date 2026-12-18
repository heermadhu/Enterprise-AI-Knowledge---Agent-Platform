"""store document embeddings with chunks

Revision ID: 3d8e6e3f64a1
Revises: 076b1afec96a
Create Date: 2026-12-18
"""

from alembic import op
import sqlalchemy as sa
from pgvector.sqlalchemy import Vector


revision = "3d8e6e3f64a1"
down_revision = "076b1afec96a"
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.execute("CREATE EXTENSION IF NOT EXISTS vector")
    op.add_column("document_chunks", sa.Column("embedding", Vector(), nullable=True))
    op.add_column(
        "document_chunks",
        sa.Column("embedding_signature", sa.String(length=512), nullable=True),
    )
    op.add_column(
        "document_chunks",
        sa.Column(
            "metadata_json",
            sa.JSON(),
            nullable=False,
            server_default=sa.text("'{}'::json"),
        ),
    )
    op.alter_column("document_chunks", "metadata_json", server_default=None)


def downgrade() -> None:
    op.drop_column("document_chunks", "metadata_json")
    op.drop_column("document_chunks", "embedding_signature")
    op.drop_column("document_chunks", "embedding")
