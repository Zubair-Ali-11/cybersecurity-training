"""Request and response shapes. FastAPI validates data against these."""
from decimal import Decimal

from pydantic import BaseModel, Field, field_validator


class RegisterRequest(BaseModel):
    username: str = Field(min_length=3, max_length=50)
    password: str = Field(min_length=8)

    @field_validator("password")
    @classmethod
    def check_length(cls, value: str) -> str:
        # bcrypt only accepts up to 72 bytes.
        if len(value.encode()) > 72:
            raise ValueError("Password must be at most 72 bytes")
        return value


class TokenResponse(BaseModel):
    access_token: str
    token_type: str = "bearer"


class DepositRequest(BaseModel):
    # Must be positive, max 2 decimal places.
    amount: Decimal = Field(gt=0, le=1_000_000, decimal_places=2)


class BalanceResponse(BaseModel):
    account_id: int
    balance: Decimal  # in rupees


class AdminUserResponse(BaseModel):
    id: int
    username: str
    roles: list[str]
    balance: Decimal  # in rupees
