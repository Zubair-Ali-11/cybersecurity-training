"""SQL tables. Each class is one table, each attribute is one column."""
from datetime import datetime, timezone

from sqlalchemy import ForeignKey, String
from sqlalchemy.orm import Mapped, mapped_column

from database import Base


class User(Base):
    __tablename__ = "users"

    id: Mapped[int] = mapped_column(primary_key=True)
    username: Mapped[str] = mapped_column(String(50), unique=True, index=True)
    # Only the hash is stored, never the real password.
    password_hash: Mapped[str] = mapped_column(String(100))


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
