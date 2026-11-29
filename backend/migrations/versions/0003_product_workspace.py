"""Expand product catalog and associate campaigns with products.

Revision ID: 0003_product_workspace
Revises: 0002_lead_attribution
"""
from alembic import op
import sqlalchemy as sa
from sqlalchemy import inspect

revision = "0003_product_workspace"
down_revision = "0002_lead_attribution"
branch_labels = None
depends_on = None

PRODUCT_COLUMNS = [
    ("sku", sa.String(100)), ("category", sa.String(120)), ("subcategory", sa.String(120)),
    ("brand", sa.String(120)), ("model", sa.String(120)), ("short_description", sa.Text()),
    ("cost", sa.Numeric(12, 2)), ("production_days", sa.Integer()), ("warranty", sa.String(255)),
    ("store_url", sa.Text()), ("dimensions", sa.JSON()), ("weight", sa.Numeric(12, 3)),
    ("materials", sa.Text()), ("finish", sa.String(255)), ("technical_specs", sa.JSON()),
    ("compatibilities", sa.JSON()), ("accessories", sa.JSON()), ("image_url", sa.Text()),
    ("gallery", sa.JSON()), ("videos", sa.JSON()), ("documents", sa.JSON()),
    ("external_id", sa.String(120)),
]

def upgrade():
    existing = {c["name"] for c in inspect(op.get_bind()).get_columns("products")}
    with op.batch_alter_table("products") as batch:
        for name, column_type in PRODUCT_COLUMNS:
            if name not in existing:
                batch.add_column(sa.Column(name, column_type, nullable=True))
    indexes = {i["name"] for i in inspect(op.get_bind()).get_indexes("products")}
    if "ix_products_category" not in indexes:
        op.create_index("ix_products_category", "products", ["category"])
    if "ix_products_external_id" not in indexes:
        op.create_index("ix_products_external_id", "products", ["external_id"])
    uniques = {u.get("name") for u in inspect(op.get_bind()).get_unique_constraints("products")}
    if "uq_products_organization_sku" not in uniques:
        with op.batch_alter_table("products") as batch:
            batch.create_unique_constraint("uq_products_organization_sku", ["organization_id", "sku"])
    campaign_columns = {c["name"] for c in inspect(op.get_bind()).get_columns("campaigns")}
    if "product_id" not in campaign_columns:
        with op.batch_alter_table("campaigns") as batch:
            batch.add_column(sa.Column("product_id", sa.String(36), nullable=True))
            batch.create_foreign_key("fk_campaigns_product_id_products", "products", ["product_id"], ["id"], ondelete="SET NULL")
        op.create_index("ix_campaigns_product_id", "campaigns", ["product_id"])

def downgrade():
    campaign_columns = {c["name"] for c in inspect(op.get_bind()).get_columns("campaigns")}
    if "product_id" in campaign_columns:
        indexes = {i["name"] for i in inspect(op.get_bind()).get_indexes("campaigns")}
        if "ix_campaigns_product_id" in indexes:
            op.drop_index("ix_campaigns_product_id", table_name="campaigns")
        with op.batch_alter_table("campaigns") as batch:
            batch.drop_constraint("fk_campaigns_product_id_products", type_="foreignkey")
            batch.drop_column("product_id")
    uniques = {u.get("name") for u in inspect(op.get_bind()).get_unique_constraints("products")}
    if "uq_products_organization_sku" in uniques:
        with op.batch_alter_table("products") as batch:
            batch.drop_constraint("uq_products_organization_sku", type_="unique")
    indexes = {i["name"] for i in inspect(op.get_bind()).get_indexes("products")}
    if "ix_products_external_id" in indexes:
        op.drop_index("ix_products_external_id", table_name="products")
    if "ix_products_category" in indexes:
        op.drop_index("ix_products_category", table_name="products")
    existing = {c["name"] for c in inspect(op.get_bind()).get_columns("products")}
    with op.batch_alter_table("products") as batch:
        for name, _ in reversed(PRODUCT_COLUMNS):
            if name in existing:
                batch.drop_column(name)
