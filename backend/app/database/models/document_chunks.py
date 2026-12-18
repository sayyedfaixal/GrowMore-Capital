from __future__ import annotations

from datetime import datetime
from uuid import UUID, uuid4

from pgvector.sqlalchemy import Vector
from sqlalchemy import DateTime, ForeignKey, Integer, String, Text, func
from sqlalchemy.dialects.postgresql import JSONB, TSVECTOR
from sqlalchemy.orm import Mapped, mapped_column

from app.config import settings
from app.database.models.base import Base


class DocumentChunk(Base):
    """Retrieval-ready passage: chunk text, metadata, embedding, and
    generated full-text search vector.

    The `embedding` column is a pgvector `Vector(dimensions)` sized from
    settings. The `search_vector` column is a generated `tsvector` populated
    by the migration (not directly writable by SQLAlchemy). The `metadata`
    JSONB column holds ticker, company, filing type, filing date, year,
    page, section, and source offsets.
    """

    __tablename__ = "document_chunks"

    id: Mapped[UUID] = mapped_column(primary_key=True, default=uuid4)

    document_id: Mapped[UUID] = mapped_column(
        ForeignKey("source_documents.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )

    # Chunk position within the source document
    chunk_index: Mapped[int] = mapped_column(Integer, nullable=False)
    page: Mapped[int | None] = mapped_column(Integer)
    section: Mapped[str | None] = mapped_column(String(255))

    # Passage content
    text: Mapped[str] = mapped_column(Text, nullable=False)
    token_count: Mapped[int | None] = mapped_column(Integer)

    # Semantic embedding (pgvector)
    embedding: Mapped[list[float] | None] = mapped_column(
        Vector(settings.openai_embedding_dimensions)
    )

    # Full-text search vector — generated column, managed in the migration.
    # Declared here so Alembic can detect the column; the GENERATED ALWAYS
    # expression and GIN index are written explicitly in the migration.
    search_vector: Mapped[str | None] = mapped_column(TSVECTOR)

    # Flexible metadata: ticker, company, filing type, filing date, year,
    # accession number, page, section, source offsets.
    metadata_: Mapped[dict | None] = mapped_column("metadata", JSONB)

    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now(), nullable=False
    )
