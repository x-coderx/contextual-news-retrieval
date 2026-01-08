from __future__ import annotations

from alembic import op
import sqlalchemy as sa
import sqlalchemy.dialects.postgresql as pg

revision = "0001"
down_revision = None
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.create_table(
        "articles",
        sa.Column("id", pg.UUID(as_uuid=True), primary_key=True),
        sa.Column("title", sa.String(length=512), nullable=False),
        sa.Column("description", sa.Text(), nullable=True),
        sa.Column("content", sa.Text(), nullable=True),
        sa.Column("url", sa.String(length=1024), nullable=False, unique=True),
        sa.Column("source", sa.String(length=255), nullable=False),
        sa.Column("author", sa.String(length=255), nullable=True),
        sa.Column("published_at", sa.DateTime(timezone=True), nullable=False),
        sa.Column("image_url", sa.String(length=1024), nullable=True),
        sa.Column("language", sa.String(length=32), nullable=True),
        sa.Column("country", sa.String(length=32), nullable=True),
    )
    op.create_index("ix_articles_published_at", "articles", ["published_at"])
    op.create_index("ix_articles_url", "articles", ["url"], unique=True)

    op.create_table(
        "article_categories",
        sa.Column("id", sa.Integer(), primary_key=True),
        sa.Column("article_id", pg.UUID(as_uuid=True), sa.ForeignKey("articles.id")),
        sa.Column("category", sa.String(length=64), nullable=False),
        sa.UniqueConstraint("article_id", "category", name="uq_article_category"),
    )

    op.create_table(
        "article_fingerprints",
        sa.Column("id", sa.Integer(), primary_key=True),
        sa.Column("article_id", pg.UUID(as_uuid=True), sa.ForeignKey("articles.id")),
        sa.Column("fingerprint", sa.String(length=128), nullable=False, unique=True),
    )
    op.create_index(
        "ix_article_fingerprints_fingerprint",
        "article_fingerprints",
        ["fingerprint"],
        unique=True,
    )

    op.create_table(
        "summaries",
        sa.Column("id", sa.Integer(), primary_key=True),
        sa.Column("article_id", pg.UUID(as_uuid=True), sa.ForeignKey("articles.id")),
        sa.Column("provider", sa.String(length=128), nullable=False),
        sa.Column("summary_text", sa.Text(), nullable=False),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
        sa.Column("grounded_citations", sa.Text(), nullable=False),
        sa.Column("safety_flags", sa.Text(), nullable=False),
    )


def downgrade() -> None:
    op.drop_table("summaries")
    op.drop_index("ix_article_fingerprints_fingerprint", table_name="article_fingerprints")
    op.drop_table("article_fingerprints")
    op.drop_table("article_categories")
    op.drop_index("ix_articles_url", table_name="articles")
    op.drop_index("ix_articles_published_at", table_name="articles")
    op.drop_table("articles")
