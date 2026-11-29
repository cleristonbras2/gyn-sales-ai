"""Create the original organization scoped schema (frozen baseline)."""
from alembic import op
import sqlalchemy as sa

revision = "0001_initial"
down_revision = None
branch_labels = None
depends_on = None


def timestamps():
    return [
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
        sa.Column("updated_at", sa.DateTime(timezone=True), nullable=False),
    ]


def upgrade():
    op.create_table("organizations", sa.Column("id", sa.String(36), primary_key=True), *timestamps(), sa.Column("name", sa.String(200), nullable=False))
    op.create_table("permissions", sa.Column("id", sa.String(36), primary_key=True), *timestamps(), sa.Column("code", sa.String(100), nullable=False, unique=True), sa.Column("description", sa.String(255), nullable=False))
    op.create_table("roles", sa.Column("id", sa.String(36), primary_key=True), *timestamps(), sa.Column("organization_id", sa.String(36), sa.ForeignKey("organizations.id", ondelete="CASCADE"), nullable=True), sa.Column("name", sa.String(80), nullable=False))
    op.create_index("ix_roles_organization_id", "roles", ["organization_id"])
    op.create_table("users", sa.Column("id", sa.String(36), primary_key=True), *timestamps(), sa.Column("organization_id", sa.String(36), sa.ForeignKey("organizations.id", ondelete="CASCADE"), nullable=False), sa.Column("email", sa.String(320), nullable=False), sa.Column("name", sa.String(200), nullable=False), sa.Column("password_hash", sa.String(255), nullable=False), sa.Column("active", sa.Boolean(), nullable=False), sa.UniqueConstraint("organization_id", "email"))
    op.create_index("ix_users_organization_id", "users", ["organization_id"])
    op.create_table("user_roles", sa.Column("user_id", sa.String(36), sa.ForeignKey("users.id", ondelete="CASCADE"), primary_key=True), sa.Column("role_id", sa.String(36), sa.ForeignKey("roles.id", ondelete="CASCADE"), primary_key=True))
    op.create_table("role_permissions", sa.Column("role_id", sa.String(36), sa.ForeignKey("roles.id", ondelete="CASCADE"), primary_key=True), sa.Column("permission_id", sa.String(36), sa.ForeignKey("permissions.id", ondelete="CASCADE"), primary_key=True))
    op.create_table("products", sa.Column("id", sa.String(36), primary_key=True), *timestamps(), sa.Column("organization_id", sa.String(36), sa.ForeignKey("organizations.id", ondelete="CASCADE"), nullable=False), sa.Column("name", sa.String(200), nullable=False), sa.Column("description", sa.Text(), nullable=False), sa.Column("price", sa.Numeric(12, 2), nullable=False), sa.Column("active", sa.Boolean(), nullable=False))
    op.create_index("ix_products_organization_id", "products", ["organization_id"])
    op.create_table("campaigns", sa.Column("id", sa.String(36), primary_key=True), *timestamps(), sa.Column("organization_id", sa.String(36), sa.ForeignKey("organizations.id", ondelete="CASCADE"), nullable=False), sa.Column("name", sa.String(200), nullable=False), sa.Column("channel", sa.String(80), nullable=False), sa.Column("status", sa.String(30), nullable=False), sa.Column("archived", sa.Boolean(), nullable=False))
    op.create_index("ix_campaigns_organization_id", "campaigns", ["organization_id"])
    op.create_table("leads", sa.Column("id", sa.String(36), primary_key=True), *timestamps(), sa.Column("organization_id", sa.String(36), sa.ForeignKey("organizations.id", ondelete="CASCADE"), nullable=False), sa.Column("name", sa.String(200), nullable=False), sa.Column("email", sa.String(320), nullable=False), sa.Column("phone", sa.String(40), nullable=False), sa.Column("status", sa.String(40), nullable=False), sa.Column("source", sa.String(100), nullable=False))
    op.create_index("ix_leads_organization_id", "leads", ["organization_id"])
    op.create_table("audit_logs", sa.Column("id", sa.String(36), primary_key=True), *timestamps(), sa.Column("organization_id", sa.String(36), sa.ForeignKey("organizations.id", ondelete="CASCADE"), nullable=False), sa.Column("user_id", sa.String(36), sa.ForeignKey("users.id", ondelete="SET NULL"), nullable=True), sa.Column("action", sa.String(100), nullable=False), sa.Column("entity_type", sa.String(100), nullable=False), sa.Column("entity_id", sa.String(36), nullable=False), sa.Column("details", sa.Text(), nullable=False))
    op.create_index("ix_audit_logs_organization_id", "audit_logs", ["organization_id"])
    op.create_table("integration_settings", sa.Column("id", sa.String(36), primary_key=True), *timestamps(), sa.Column("organization_id", sa.String(36), sa.ForeignKey("organizations.id", ondelete="CASCADE"), nullable=False), sa.Column("provider", sa.String(100), nullable=False), sa.Column("enabled", sa.Boolean(), nullable=False), sa.Column("config_json", sa.Text(), nullable=False))
    op.create_index("ix_integration_settings_organization_id", "integration_settings", ["organization_id"])


def downgrade():
    op.drop_index("ix_integration_settings_organization_id", table_name="integration_settings")
    op.drop_table("integration_settings")
    op.drop_index("ix_audit_logs_organization_id", table_name="audit_logs")
    op.drop_table("audit_logs")
    op.drop_index("ix_leads_organization_id", table_name="leads")
    op.drop_table("leads")
    op.drop_index("ix_campaigns_organization_id", table_name="campaigns")
    op.drop_table("campaigns")
    op.drop_index("ix_products_organization_id", table_name="products")
    op.drop_table("products")
    op.drop_table("role_permissions")
    op.drop_table("user_roles")
    op.drop_index("ix_users_organization_id", table_name="users")
    op.drop_table("users")
    op.drop_index("ix_roles_organization_id", table_name="roles")
    op.drop_table("roles")
    op.drop_table("permissions")
    op.drop_table("organizations")
