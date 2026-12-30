# Bank API (FastAPI + SQLite + JWT)

## Run
    python -m venv venv
    source venv/bin/activate        # Windows: venv\Scripts\activate
    pip install -r requirements.txt
    uvicorn main:app --reload

Open http://127.0.0.1:8000/docs

## Test in /docs
1. POST /register with a username and password (8+ characters).
2. Click **Authorize** (top right), enter the same username and password.
3. POST /deposit with {"amount": 500}
4. GET /balance

## Endpoints
| Method | Path      | Auth | Body               |
|--------|-----------|------|--------------------|
| POST   | /register | No   | JSON               |
| POST   | /login    | No   | Form data          |
| POST   | /deposit  | JWT  | JSON               |
| GET    | /balance  | JWT  | none               |
