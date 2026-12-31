"""SQL tables. Each class is one table, each attribute is one column."""
from datetime import datetime, timezone

from sqlalchemy import Column, ForeignKey, String, Table
from sqlalchemy.orm import Mapped, mapped_column, relationship

from database import Base

# ── RBAC association tables ─────────────────────────────────────────
# These are pure link tables: no columns of their own besides the two
# foreign keys, so they don't need a full model class. Each row just
# means "this user has this role" / "this role has this permission".
user_roles = Table(
    "user_roles",
    Base.metadata,
    Column("user_id", ForeignKey("users.id"), primary_key=True),
    Column("role_id", ForeignKey("roles.id"), primary_key=True),
)

role_permissions = Table(
    "role_permissions",
    Base.metadata,
    Column("role_id", ForeignKey("roles.id"), primary_key=True),
    Column("permission_id", ForeignKey("permissions.id"), primary_key=True),
)


class Role(Base):
    """E.g. 'admin', 'user'. A role is just a named bundle of permissions."""
    __tablename__ = "roles"

    id: Mapped[int] = mapped_column(primary_key=True)
    name: Mapped[str] = mapped_column(String(50), unique=True)
    permissions: Mapped[list["Permission"]] = relationship(secondary=role_permissions)


class Permission(Base):
    """E.g. 'users:list'. One specific allowed action."""
    __tablename__ = "permissions"

    id: Mapped[int] = mapped_column(primary_key=True)
    name: Mapped[str] = mapped_column(String(50), unique=True)


class User(Base):
    __tablename__ = "users"

    id: Mapped[int] = mapped_column(primary_key=True)
    username: Mapped[str] = mapped_column(String(50), unique=True, index=True)
    # Only the hash is stored, never the real password.
    password_hash: Mapped[str] = mapped_column(String(100))
    # A user can hold several roles; a role can belong to several users.
    roles: Mapped[list["Role"]] = relationship(secondary=user_roles)


class Account(Base):
    __tablename__ = "accounts"

    id: Mapped[int] = mapped_column(primary_key=True)
    # unique=True means one account per user.
    user_id: Mapped[int] = mapped_column(ForeignKey("users.id"), unique=True)
    # Money is stored as whole paisa (100 paisa = 1 rupee).
    # Floats cause rounding errors, integers don't.
    balance: Mapped[int] = mapped_column(default=0)


class Transaction(Base):
    """History of deposits, so you can see how a balance was built up."""
    __tablename__ = "transactions"

    id: Mapped[int] = mapped_column(primary_key=True)
    account_id: Mapped[int] = mapped_column(ForeignKey("accounts.id"), index=True)
    amount: Mapped[int]  # in paisa
    created_at: Mapped[datetime] = mapped_column(
        default=lambda: datetime.now(timezone.utc)
    )
