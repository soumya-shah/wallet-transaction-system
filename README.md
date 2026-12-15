Wallet Transaction System

A backend for a digital wallet built with Python, FastAPI, SQLAlchemy and MySQL. It supports user registration and login, adding money, and wallet-to-wallet transfers, with a focus on keeping balances correct under duplicate and concurrent requests.

Features:

- Authentication:user registration and login with bcrypt password hashing and JWT access tokens.
- Idempotent add-money: each add-money request carries an idempotency key. A repeated request with the same key and amount returns the original result without crediting twice; the same key with a different amount is rejected as a conflict.
- Safe concurrent updates:wallet rows are locked with `SELECT ... FOR UPDATE`, so simultaneous requests cannot cause lost updates or overdrafts.
- Atomic transfers: the debit and credit of a transfer happen in one database transaction. If any step fails, everything is rolled back.
- Deadlock prevention:** during a transfer, both wallets are locked together in a consistent order, so opposite transfers (A to B and B to A) cannot block each other.
- Transaction history: list your transactions or fetch a single one by id.

 Tech Stack

Python, FastAPI, SQLAlchemy, MySQL, JWT, bcrypt

API Endpoints

| Method | Endpoint | Description |
| --- | --- | --- |
| POST | `/auth/register` | Create a new user |
| POST | `/auth/login` | Log in and get a JWT token |
| GET | `/auth/me` | Get the logged-in user |
| GET | `/wallet/me` | Get your wallet and balance |
| POST | `/wallet/add-money` | Add money (idempotent) |
| POST | `/wallet/transfer` | Transfer money to another wallet |
| GET | `/transactions/history` | List your transactions |
| GET | `/transactions/{transaction_id}` | Get one transaction |

Interactive API docs are available at `http://127.0.0.1:8000/docs` once the server is running.

## Project Structure

```
app/
  core/       # security: password hashing, JWT
  models/     # SQLAlchemy models (user, wallet, transaction, fraud alert)
  routes/     # auth, wallet and transaction endpoints
  schemas/    # Pydantic request/response models
  config.py
  database.py
  main.py
sql/          # database schema
tests/        # unit tests
```

## Setup

1. Clone the repository and create a virtual environment:
2. Create the MySQL database and tables using the schema in `sql/database.sql`.
3. Copy `.env.example` to `.env` and fill in your own values:
4. Run the server:
uvicorn app.main:app --reload

