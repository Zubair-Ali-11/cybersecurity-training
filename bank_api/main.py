"""API endpoints. Run with: uvicorn main:app --reload"""
from decimal import Decimal

from fastapi import Depends, FastAPI, HTTPException
from fastapi.security import OAuth2PasswordRequestForm
from sqlalchemy import select, update
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from auth import create_token, get_current_user, hash_password, require_permission, verify_password
from database import Base, engine, get_db
from models import Account, Role, Transaction, User
from schemas import (
    AdminUserResponse,
    BalanceResponse,
    DepositRequest,
    RegisterRequest,
    TokenResponse,
)

# Creates any missing tables on startup.
Base.metadata.create_all(engine)

app = FastAPI(title="Bank API")


def get_account(db: Session, user: User) -> Account:
    return db.scalars(select(Account).where(Account.user_id == user.id)).one()


def balance_response(account: Account) -> BalanceResponse:
    # Convert stored paisa back to rupees.
    return BalanceResponse(
        account_id=account.id, balance=Decimal(account.balance) / 100
    )


@app.post("/register", status_code=201)
def register(data: RegisterRequest, db: Session = Depends(get_db)):
    user = User(username=data.username, password_hash=hash_password(data.password))
    try:
        db.add(user)
        db.flush()  # sends the insert so user.id exists, not yet saved
        db.add(Account(user_id=user.id))
        db.commit()  # user and account are saved together, or not at all
    except IntegrityError:  # the unique username rule was broken
        db.rollback()
        raise HTTPException(409, "Username already taken")
    return {"message": "Registered successfully", "user_id": user.id}


# Login takes form data (not JSON). This is the OAuth2 standard.
@app.post("/login", response_model=TokenResponse)
def login(
    form: OAuth2PasswordRequestForm = Depends(), db: Session = Depends(get_db)
):
    user = db.scalars(select(User).where(User.username == form.username)).first()
    # Same message for both cases, so attackers can't discover usernames here.
    if user is None or not verify_password(form.password, user.password_hash):
        raise HTTPException(401, "Wrong username or password")
    return TokenResponse(access_token=create_token(user.id))


@app.post("/deposit", response_model=BalanceResponse)
def deposit(
    data: DepositRequest,
    user: User = Depends(get_current_user),  # requires a valid token
    db: Session = Depends(get_db),
):
    # The account comes from the token, so users can't touch other accounts.
    account = get_account(db, user)
    paisa = int(data.amount * 100)

    # The database does the addition, so two deposits at once don't overwrite
    # each other.
    db.execute(
        update(Account)
        .where(Account.id == account.id)
        .values(balance=Account.balance + paisa)
    )
    db.add(Transaction(account_id=account.id, amount=paisa))
    db.commit()
    db.refresh(account)  # reload the new balance
    return balance_response(account)


@app.get("/balance", response_model=BalanceResponse)
def balance(
    user: User = Depends(get_current_user), db: Session = Depends(get_db)
):
    return balance_response(get_account(db, user))


# ── Added for the team lead's request: GET /balance/{user_id} ──────────
# ⚠ Deliberately vulnerable: BOLA (Broken Object Level Authorization).
# Any logged-in user can read ANY other user's balance by changing the
# number in the URL — the code never checks that user_id belongs to the
# token's owner. Kept this way on purpose, to demonstrate the bug.
@app.get("/balance/{user_id}", response_model=BalanceResponse)
def balance_by_user_id(
    user_id: int,
    user: User = Depends(get_current_user),  # proves you're logged in...
    db: Session = Depends(get_db),           # ...but not that it's YOUR id
):
    account = db.scalars(
        select(Account).where(Account.user_id == user_id)
    ).first()
    if account is None:
        raise HTTPException(404, "No such user")
    return balance_response(account)


# ── Helper: build an AdminUserResponse from a User row ──────────────
def admin_user_response(db: Session, target: User) -> AdminUserResponse:
    acct = db.scalars(select(Account).where(Account.user_id == target.id)).first()
    balance = Decimal(acct.balance) / 100 if acct else Decimal(0)
    return AdminUserResponse(
        id=target.id,
        username=target.username,
        roles=[r.name for r in target.roles],
        balance=balance,
    )


# ── RBAC-protected endpoints ─────────────────────────────────────────
# Each route asks for a specific PERMISSION, not a role name. Whether
# that permission belongs to a role, and which roles a user holds, is
# all stored in the database (roles, permissions, user_roles,
# role_permissions) -- this function never hardcodes "admin" anywhere.
@app.get("/admin/users", response_model=list[AdminUserResponse])
def list_users(
    caller: User = Depends(require_permission("users:list")),
    db: Session = Depends(get_db),
):
    users = db.scalars(select(User)).all()
    return [admin_user_response(db, u) for u in users]


@app.get("/admin/users/{user_id}", response_model=AdminUserResponse)
def get_user(
    user_id: int,
    caller: User = Depends(require_permission("users:read")),
    db: Session = Depends(get_db),
):
    target = db.get(User, user_id)
    if target is None:
        raise HTTPException(404, "No such user")
    return admin_user_response(db, target)


@app.post("/admin/users/{user_id}/promote", response_model=AdminUserResponse)
def promote_user(
    user_id: int,
    caller: User = Depends(require_permission("users:promote")),
    db: Session = Depends(get_db),
):
    """Gives the target user the 'admin' role. Only someone who already
    holds users:promote (normally: an existing admin) can call this --
    there is no way for a user to grant themself a role."""
    target = db.get(User, user_id)
    if target is None:
        raise HTTPException(404, "No such user")

    admin_role = db.scalars(select(Role).where(Role.name == "admin")).first()
    if admin_role is None:
        raise HTTPException(500, "admin role not seeded -- run seed.py")
    if admin_role not in target.roles:
        target.roles.append(admin_role)
        db.commit()
        db.refresh(target)

    return admin_user_response(db, target)
