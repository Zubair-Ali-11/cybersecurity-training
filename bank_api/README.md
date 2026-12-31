# Bank API (FastAPI + SQLite + JWT + RBAC)

## Run
    python -m venv venv
    source venv/bin/activate        # Windows: venv\Scripts\activate
    pip install -r requirements.txt
    python -m uvicorn main:app --reload

Open http://127.0.0.1:8000/docs

## Test in /docs
**Regular user flow**
1. POST /register with a username and password (8+ characters).
2. Click **Authorize** (top right), enter the same username and password.
3. POST /deposit with {"amount": 500}
4. GET /balance

**Admin / RBAC flow**
1. Register a user, then give it the `admin` role directly in the database (see below).
2. Click **Authorize** and log in as that user.
3. GET /admin/users — lists every user and their roles.
4. GET /admin/users/{user_id} — one user by id.
5. POST /admin/users/{user_id}/promote — gives another user the `admin` role.
6. Log in as a user without the admin role and try the same routes — expect `403`.

## Endpoints
| Method | Path                          | Auth           | Body      |
|--------|-------------------------------|----------------|-----------|
| POST   | /register                     | No             | JSON      |
| POST   | /login                        | No             | Form data |
| POST   | /deposit                      | JWT            | JSON      |
| GET    | /balance                      | JWT            | none      |
| GET    | /balance/{user_id}            | JWT (any user) | none      |
| GET    | /admin/users                  | users:list     | none      |
| GET    | /admin/users/{user_id}        | users:read     | none      |
| POST   | /admin/users/{user_id}/promote| users:promote  | none      |

`/balance/{user_id}` is intentionally left without an ownership check —
it exists to demonstrate BOLA (Broken Object Level Authorization) for
security testing/training. Every `/admin/*` route is properly gated.

## RBAC model
    users ──< user_roles >── roles ──< role_permissions >── permissions

- A **user** can hold one or more **roles**.
- A **role** can carry one or more **permissions**.
- Permissions are checked fresh from the database on every request —
  a role change takes effect on a user's very next request, without
  needing to log in again.

There's no public endpoint to self-assign a role. Promote a user by
hand, directly against the database:

    from database import SessionLocal
    from models import Role, User

    db = SessionLocal()
    user = db.query(User).filter(User.username == "alice").first()
    admin_role = db.query(Role).filter(Role.name == "admin").first()
    user.roles.append(admin_role)
    db.commit()

If no `admin` role exists yet, create it first:

    from models import Permission, Role
    role = Role(name="admin")
    role.permissions = [
        Permission(name=p) for p in ["users:list", "users:read", "users:promote"]
    ]
    db.add(role)
    db.commit()

## Notes
- Money is stored as integer paisa (100 paisa = 1 rupee) to avoid
  floating-point rounding errors.
- Passwords are hashed with bcrypt; plaintext passwords are never stored.
- JWTs expire after 30 minutes and cannot be revoked early.
- This is a learning/demo project: plain HTTP, no login rate limiting,
  and deposits aren't verified against a real payment source.