"""Add campaign and product attribution to leads.

Revision ID: 0002_lead_attribution
Revises: 0001_initial
"""
from alembic import op
import sqlalchemy as sa
from sqlalchemy import inspect

revision = "0002_lead_attribution"
down_revision = "0001_initial"
branch_labels = None
depends_on = None


def upgrade():
    inspector = inspect(op.get_bind())
    existing = {column["name"] for column in inspector.get_columns("leads")}
    additions = []
    if "campaign_id" not in existing:
        additions.append(("campaign_id", "campaigns"))
    if "product_id" not in existing:
        additions.append(("product_id", "products"))
    if additions:
        with op.batch_alter_table("leads") as batch:
            for column, _ in additions:
                batch.add_column(sa.Column(column, sa.String(36), nullable=True))
            for column, table in additions:
                batch.create_foreign_key(f"fk_leads_{column}_{table}", table, [column], ["id"], ondelete="SET NULL")
    indexes = {index["name"] for index in inspector.get_indexes("leads")}
    if "ix_leads_campaign_id" not in indexes:
        op.create_index("ix_leads_campaign_id", "leads", ["campaign_id"])
    if "ix_leads_product_id" not in indexes:
        op.create_index("ix_leads_product_id", "leads", ["product_id"])


def downgrade():
    inspector = inspect(op.get_bind())
    indexes = {index["name"] for index in inspector.get_indexes("leads")}
    if "ix_leads_product_id" in indexes:
        op.drop_index("ix_leads_product_id", table_name="leads")
    if "ix_leads_campaign_id" in indexes:
        op.drop_index("ix_leads_campaign_id", table_name="leads")
    existing = {column["name"] for column in inspector.get_columns("leads")}
    drops = [column for column in ("product_id", "campaign_id") if column in existing]
    if drops:
        with op.batch_alter_table("leads") as batch:
            for column, table in (("product_id", "products"), ("campaign_id", "campaigns")):
                if column in drops:
                    batch.drop_constraint(f"fk_leads_{column}_{table}", type_="foreignkey")
                    batch.drop_column(column)
