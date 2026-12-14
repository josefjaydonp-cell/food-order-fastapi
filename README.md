# Saffron & Slate Food Ordering

Responsive food ordering application using FastAPI, SQLAlchemy, SQLite, JWT, and a browser frontend. Existing `food_app.db` is retained; the current legacy tables are left intact and the application uses new, namespaced tables.

## Start

1. Create and activate a virtual environment, then install `pip install -r requirements.txt`.
2. Copy `.env.example` to `.env`; set `JWT_SECRET` to a private random value (32+ characters). Set `INITIAL_ADMIN_USERNAME` and a strong `INITIAL_ADMIN_PASSWORD` to create the first administrator at startup. The bootstrap runs only if no admin exists.
3. Start with `uvicorn main:app --reload` and visit `http://127.0.0.1:8000`.

New registrations are staff accounts in pending status. An admin must approve them before they can sign in. Remove the bootstrap credentials from `.env` after the initial admin has been created. No default admin credentials are created.

## Features

- Six seeded, editable menu dishes; search, categories, basket quantity controls, backend-priced checkout, order confirmation, personal order history and statuses.
- Admin dashboard with user approvals, menu availability and editing, order status management, statistics, recent orders, and daily revenue.
- PBKDF2-HMAC-SHA256 password hashing, expiring HS256 JWTs, role checks and per-user order authorization.
- The prior `users` and `orders` tables remain untouched to preserve existing data.

## API

Interactive schema: `/docs`. Routes are grouped under `/api`: `auth`, `users`, `food`, `orders`, and `admin`. Admin order deletion requires the order to be cancelled first. Menu deletion marks an item unavailable so historic order lines remain meaningful.

## Configuration

See `.env.example` for database URL, allowed CORS origins, token lifetime, JWT secret, and optional one-time admin bootstrap. Keep `.env` private. SQLite is the default.

## Tests

Run `pytest` after installing dependencies.
