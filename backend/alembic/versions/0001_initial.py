"""create initial schema

Revision ID: 0001_initial
Revises:
Create Date: 2026-03-15
"""

from alembic import op
import sqlalchemy as sa
from sqlalchemy.dialects import postgresql

revision = "0001_initial"
down_revision = None
branch_labels = None
depends_on = None


def upgrade() -> None:
    evidence_strength_enum = sa.Enum("high", "medium", "weak", name="evidencestrength")
    job_status_enum = sa.Enum("queued", "running", "completed", "failed", name="jobstatus")
    evidence_strength_enum.create(op.get_bind(), checkfirst=True)
    job_status_enum.create(op.get_bind(), checkfirst=True)

    op.create_table("raw_sources",
        sa.Column("id", postgresql.UUID(as_uuid=True), primary_key=True),
        sa.Column("source_name", sa.String(120), nullable=False),
        sa.Column("source_type", sa.String(80), nullable=False),
        sa.Column("source_url", sa.Text(), nullable=True),
        sa.Column("captured_at", sa.DateTime(), nullable=False),
        sa.Column("raw_payload", sa.JSON(), nullable=False),
    )

    op.create_table("source_snapshots",
        sa.Column("id", postgresql.UUID(as_uuid=True), primary_key=True),
        sa.Column("raw_source_id", postgresql.UUID(as_uuid=True), sa.ForeignKey("raw_sources.id"), nullable=True),
        sa.Column("raw_snapshot_path", sa.Text(), nullable=False),
        sa.Column("content_hash", sa.String(128), nullable=True),
        sa.Column("captured_at", sa.DateTime(), nullable=False),
    )

    op.create_table("normalized_records",
        sa.Column("id", postgresql.UUID(as_uuid=True), primary_key=True),
        sa.Column("source_name", sa.String(120), nullable=False),
        sa.Column("source_type", sa.String(80), nullable=False),
        sa.Column("source_url", sa.Text(), nullable=True),
        sa.Column("captured_at", sa.DateTime(), nullable=False),
        sa.Column("raw_snapshot_path", sa.Text(), nullable=True),
        sa.Column("competitor", sa.String(80), nullable=False),
        sa.Column("organization_name", sa.String(120), nullable=True),
        sa.Column("partner_type", sa.String(80), nullable=True),
        sa.Column("role", sa.String(80), nullable=True),
        sa.Column("journey_stage", sa.String(80), nullable=True),
        sa.Column("theme", sa.String(120), nullable=True),
        sa.Column("signal_type", sa.String(120), nullable=True),
        sa.Column("evidence_strength", evidence_strength_enum, nullable=False),
        sa.Column("title", sa.String(255), nullable=True),
        sa.Column("evidence_text", sa.Text(), nullable=False),
        sa.Column("summary", sa.Text(), nullable=True),
        sa.Column("tags", sa.JSON(), nullable=False),
        sa.Column("change_detected", sa.Boolean(), nullable=False),
        sa.Column("previous_version_id", postgresql.UUID(as_uuid=True), nullable=True),
        sa.Column("importance_score", sa.Float(), nullable=False),
        sa.Column("implication_for_intel", sa.Text(), nullable=True),
        sa.Column("confidence_score", sa.Float(), nullable=False),
    )

    op.create_table("change_events",
        sa.Column("id", postgresql.UUID(as_uuid=True), primary_key=True),
        sa.Column("normalized_record_id", postgresql.UUID(as_uuid=True), sa.ForeignKey("normalized_records.id"), nullable=True),
        sa.Column("competitor", sa.String(80), nullable=False),
        sa.Column("change_summary", sa.Text(), nullable=False),
        sa.Column("significance_score", sa.Float(), nullable=False),
        sa.Column("detected_at", sa.DateTime(), nullable=False),
    )

    op.create_table("persona_queries",
        sa.Column("id", postgresql.UUID(as_uuid=True), primary_key=True),
        sa.Column("persona", sa.String(120), nullable=False),
        sa.Column("question", sa.Text(), nullable=False),
        sa.Column("answer", sa.Text(), nullable=False),
        sa.Column("evidence_ids", sa.JSON(), nullable=False),
        sa.Column("created_at", sa.DateTime(), nullable=False),
    )

    op.create_table("reports",
        sa.Column("id", postgresql.UUID(as_uuid=True), primary_key=True),
        sa.Column("report_type", sa.String(80), nullable=False),
        sa.Column("title", sa.String(255), nullable=False),
        sa.Column("content_markdown", sa.Text(), nullable=False),
        sa.Column("content_csv", sa.Text(), nullable=True),
        sa.Column("created_at", sa.DateTime(), nullable=False),
    )

    op.create_table("jobs",
        sa.Column("id", postgresql.UUID(as_uuid=True), primary_key=True),
        sa.Column("job_type", sa.String(80), nullable=False),
        sa.Column("status", job_status_enum, nullable=False),
        sa.Column("payload", sa.JSON(), nullable=False),
        sa.Column("error_message", sa.Text(), nullable=True),
        sa.Column("created_at", sa.DateTime(), nullable=False),
        sa.Column("updated_at", sa.DateTime(), nullable=False),
    )

    op.create_table("workflow_runs",
        sa.Column("id", postgresql.UUID(as_uuid=True), primary_key=True),
        sa.Column("workflow_name", sa.String(120), nullable=False),
        sa.Column("status", sa.String(40), nullable=False),
        sa.Column("trigger_source", sa.String(80), nullable=False),
        sa.Column("started_at", sa.DateTime(), nullable=False),
        sa.Column("finished_at", sa.DateTime(), nullable=True),
        sa.Column("metadata_json", sa.JSON(), nullable=False),
    )

    op.create_table("sources_config",
        sa.Column("id", postgresql.UUID(as_uuid=True), primary_key=True),
        sa.Column("source_name", sa.String(120), nullable=False, unique=True),
        sa.Column("enabled", sa.Boolean(), nullable=False),
        sa.Column("schedule_cron", sa.String(80), nullable=True),
        sa.Column("connector_type", sa.String(80), nullable=False),
        sa.Column("settings_json", sa.JSON(), nullable=False),
    )


def downgrade() -> None:
    for table in [
        "sources_config", "workflow_runs", "jobs", "reports", "persona_queries",
        "change_events", "normalized_records", "source_snapshots", "raw_sources"
    ]:
        op.drop_table(table)

    sa.Enum(name="jobstatus").drop(op.get_bind(), checkfirst=True)
    sa.Enum(name="evidencestrength").drop(op.get_bind(), checkfirst=True)
