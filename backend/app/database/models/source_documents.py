from __future__ import annotations

from datetime import date, datetime
from uuid import UUID, uuid4

from sqlalchemy import Date, DateTime, ForeignKey, String, Text, func
from sqlalchemy.dialects.postgresql import JSONB
from sqlalchemy.orm import Mapped, mapped_column

from app.database.models.base import Base


class SourceDocument(Base):
    """Original document record with filing metadata and normalized Markdown.

    Stores the extracted Markdown so the app can re-chunk, inspect, and cite
    the original text without reaching back into downloaded HTML/PDF files.
    """

    __tablename__ = "source_documents"

    id: Mapped[UUID] = mapped_column(primary_key=True, default=uuid4)

    # Filing identity
    ticker: Mapped[str] = mapped_column(String(32), nullable=False, index=True)
    company_name: Mapped[str | None] = mapped_column(String(255))
    form: Mapped[str] = mapped_column(String(32), nullable=False)
    fiscal_year: Mapped[str] = mapped_column(String(8), nullable=False, index=True)
    filing_date: Mapped[date | None] = mapped_column(Date)

    # Source location
    source_url: Mapped[str | None] = mapped_column(Text)
    local_path: Mapped[str | None] = mapped_column(Text)

    # Normalized content
    content_markdown: Mapped[str | None] = mapped_column(Text)

    # Ingestion metadata
    manifest_entry: Mapped[dict | None] = mapped_column(JSONB)
    ingested_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))

    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now(), nullable=False
    )
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        server_default=func.now(),
        onupdate=func.now(),
        nullable=False,
    )
