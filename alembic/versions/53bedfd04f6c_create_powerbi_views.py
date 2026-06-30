"""create_powerbi_views

Revision ID: 53bedfd04f6c
Revises: 28665e073200
Create Date: 2026-06-30 13:03:06.293990
"""
from collections.abc import Sequence

from alembic import op

revision: str = '53bedfd04f6c'
down_revision: str | None = '28665e073200'
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None


def upgrade() -> None:
    op.create_index(
        "idx_sla_metrics_exceeded",
        "sla_metrics",
        ["exceeded"],
    )
    op.create_index(
        "idx_financial_classifications_classification",
        "financial_classifications",
        ["classification"],
    )

    op.execute("""
        CREATE OR REPLACE VIEW vw_ticket_details AS
        SELECT
            t.id AS ticket_id,
            t.pipefy_card_id,
            t.category,
            t.technical_log,
            t.created_at_ticket,
            t.finished_at_ticket,
            v.name AS vendor_name,
            v.document AS vendor_document,
            s.started_at,
            s.finished_at,
            s.sla_limit_hours,
            s.exceeded AS sla_exceeded,
            s.penalty_amount,
            f.classification,
            f.classified_by
        FROM service_tickets t
        LEFT JOIN vendors v ON v.id = t.vendor_id
        LEFT JOIN sla_metrics s ON s.ticket_id = t.id
        LEFT JOIN financial_classifications f ON f.ticket_id = t.id;
    """)

    op.execute("""
        CREATE OR REPLACE VIEW vw_monthly_summary AS
        SELECT
            TO_CHAR(t.created_at_ticket, 'YYYY-MM') AS month,
            COUNT(t.id) AS tickets_count,
            COUNT(s.id) FILTER (WHERE s.exceeded IS TRUE) AS sla_breaches,
            COALESCE(SUM(s.penalty_amount), 0) AS penalties_total,
            COUNT(f.id) FILTER (WHERE f.classification = 'OPEX') AS opex_count,
            COUNT(f.id) FILTER (WHERE f.classification = 'CAPEX') AS capex_count
        FROM service_tickets t
        LEFT JOIN sla_metrics s ON s.ticket_id = t.id
        LEFT JOIN financial_classifications f ON f.ticket_id = t.id
        GROUP BY TO_CHAR(t.created_at_ticket, 'YYYY-MM')
        ORDER BY month;
    """)


def downgrade() -> None:
    op.execute("DROP VIEW IF EXISTS vw_monthly_summary")
    op.execute("DROP VIEW IF EXISTS vw_ticket_details")
    op.drop_index("idx_financial_classifications_classification")
    op.drop_index("idx_sla_metrics_exceeded")
