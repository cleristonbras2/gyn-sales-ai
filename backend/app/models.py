import uuid
from datetime import datetime, timezone
from sqlalchemy import String, Boolean, DateTime, ForeignKey, Numeric, Text, Table, Column, UniqueConstraint
from sqlalchemy.orm import Mapped, mapped_column, relationship
from app.db import Base

def uid(): return str(uuid.uuid4())
def now(): return datetime.now(timezone.utc)
user_roles = Table("user_roles", Base.metadata, Column("user_id", ForeignKey("users.id", ondelete="CASCADE"), primary_key=True), Column("role_id", ForeignKey("roles.id", ondelete="CASCADE"), primary_key=True))
role_permissions = Table("role_permissions", Base.metadata, Column("role_id", ForeignKey("roles.id", ondelete="CASCADE"), primary_key=True), Column("permission_id", ForeignKey("permissions.id", ondelete="CASCADE"), primary_key=True))

class Timestamped:
    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=uid)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=now)
    updated_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=now, onupdate=now)

class Organization(Timestamped, Base):
    __tablename__="organizations"
    name: Mapped[str]=mapped_column(String(200)); users: Mapped[list["User"]]=relationship(back_populates="organization")
class User(Timestamped, Base):
    __tablename__="users"; __table_args__=(UniqueConstraint("organization_id","email"),)
    organization_id: Mapped[str]=mapped_column(ForeignKey("organizations.id", ondelete="CASCADE"),index=True)
    email: Mapped[str]=mapped_column(String(320)); name: Mapped[str]=mapped_column(String(200)); password_hash: Mapped[str]=mapped_column(String(255)); active: Mapped[bool]=mapped_column(Boolean,default=True)
    organization: Mapped[Organization]=relationship(back_populates="users"); roles: Mapped[list["Role"]]=relationship(secondary=user_roles)
class Role(Timestamped, Base):
    __tablename__="roles"; organization_id: Mapped[str|None]=mapped_column(ForeignKey("organizations.id",ondelete="CASCADE"),nullable=True,index=True); name: Mapped[str]=mapped_column(String(80)); permissions: Mapped[list["Permission"]]=relationship(secondary=role_permissions)
class Permission(Timestamped, Base):
    __tablename__="permissions"; code: Mapped[str]=mapped_column(String(100),unique=True); description: Mapped[str]=mapped_column(String(255))
class Product(Timestamped, Base):
    __tablename__="products"; organization_id: Mapped[str]=mapped_column(ForeignKey("organizations.id",ondelete="CASCADE"),index=True); name: Mapped[str]=mapped_column(String(200)); description: Mapped[str]=mapped_column(Text,default=""); price: Mapped[float]=mapped_column(Numeric(12,2)); active: Mapped[bool]=mapped_column(Boolean,default=True)
class Campaign(Timestamped, Base):
    __tablename__="campaigns"; organization_id: Mapped[str]=mapped_column(ForeignKey("organizations.id",ondelete="CASCADE"),index=True); name: Mapped[str]=mapped_column(String(200)); channel: Mapped[str]=mapped_column(String(80),default="outro"); status: Mapped[str]=mapped_column(String(30),default="draft"); archived: Mapped[bool]=mapped_column(Boolean,default=False)
class Lead(Timestamped, Base):
    __tablename__="leads"; organization_id: Mapped[str]=mapped_column(ForeignKey("organizations.id",ondelete="CASCADE"),index=True); campaign_id: Mapped[str|None]=mapped_column(ForeignKey("campaigns.id",ondelete="SET NULL"),nullable=True,index=True); product_id: Mapped[str|None]=mapped_column(ForeignKey("products.id",ondelete="SET NULL"),nullable=True,index=True); name: Mapped[str]=mapped_column(String(200)); email: Mapped[str]=mapped_column(String(320)); phone: Mapped[str]=mapped_column(String(40),default=""); status: Mapped[str]=mapped_column(String(40),default="new"); source: Mapped[str]=mapped_column(String(100),default="direct")
class AuditLog(Timestamped, Base):
    __tablename__="audit_logs"; organization_id: Mapped[str]=mapped_column(ForeignKey("organizations.id",ondelete="CASCADE"),index=True); user_id: Mapped[str|None]=mapped_column(ForeignKey("users.id",ondelete="SET NULL"),nullable=True); action: Mapped[str]=mapped_column(String(100)); entity_type: Mapped[str]=mapped_column(String(100)); entity_id: Mapped[str]=mapped_column(String(36)); details: Mapped[str]=mapped_column(Text,default="")
class IntegrationSetting(Timestamped, Base):
    __tablename__="integration_settings"; organization_id: Mapped[str]=mapped_column(ForeignKey("organizations.id",ondelete="CASCADE"),index=True); provider: Mapped[str]=mapped_column(String(100)); enabled: Mapped[bool]=mapped_column(Boolean,default=False); config_json: Mapped[str]=mapped_column(Text,default="{}")
