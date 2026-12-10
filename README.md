# Food Order Management App (FastAPI + SQLite + JWT RBAC)

A full-stack food ordering and admin management web application built with **FastAPI**, **SQLite**, and **HTML/JavaScript**, featuring **JWT authentication** and **Role-Based Access Control (RBAC)**.

## Features
- **Public Ordering:** Customers can select dishes, place orders, and view instant bill calculations.
- **Persistent SQLite Storage:** Stores orders and user accounts in `food_app.db`.
- **JWT Authentication & SHA-256 Hashing:** Secures passwords and issues time-bound JWT tokens (`HS256`).
- **Admin Approval & RBAC:** New signups enter a pending state (`staff` role) until approved or rejected by an `admin`.

## Run Locally
1. `pip install -r requirements.txt`
2. `uvicorn main:app --reload`
3. Open `http://127.0.0.1:8000` (Default Admin: `josef` / `1234`).