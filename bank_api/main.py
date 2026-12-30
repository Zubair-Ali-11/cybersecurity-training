"""API endpoints. Run with: uvicorn main:app --reload"""
from decimal import Decimal

from fastapi import Depends, FastAPI, HTTPException
from fastapi.security import OAuth2PasswordRequestForm
from sqlalchemy import select, update
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from auth import create_token, get_current_user, hash_password, verify_password
from database import Base, engine, get_db
from models import Account, Transaction, User
from schemas import BalanceResponse, DepositRequest, RegisterRequest, TokenResponse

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
    # The account comes from the token, so users can't touch other accounts
    account = get_account(db, user)
    paisa = int(data.amount * 100)

    # The database does the addition, so two deposits at once don't overwrites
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
