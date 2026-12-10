from fastapi import FastAPI, Depends, HTTPException, status
from fastapi.middleware.cors import CORSMiddleware
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
import sqlite3
import hashlib
import jwt
from datetime import datetime, timedelta, timezone

app = FastAPI()

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

security = HTTPBearer()

JWT_SECRET = "super-secret-jwt-signing-key-98765"
JWT_ALGO = "HS256"

def hash_password(password: str) -> str:
    return hashlib.sha256(password.encode()).hexdigest()

menu = {
    1: {"item": "Chicken Biryani", "price": 220},
    2: {"item": "Paneer Butter Masala", "price": 180}
}

def get_db():
    conn = sqlite3.connect("food_app.db")
    conn.row_factory = sqlite3.Row
    return conn

with get_db() as conn:
    conn.execute("""
        CREATE TABLE IF NOT EXISTS orders (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            item_name TEXT,
            quantity INTEGER,
            total_amount INTEGER
        )
    """)
    # Drop old users table once to add role & is_approved columns cleanly
    conn.execute("""
        CREATE TABLE IF NOT EXISTS users (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            username TEXT UNIQUE NOT NULL,
            password_hash TEXT NOT NULL,
            role TEXT DEFAULT 'staff',
            is_approved INTEGER DEFAULT 0
        )
    """)
    # Seed 'josef' as approved Admin
    conn.execute(
        "INSERT OR IGNORE INTO users (username, password_hash, role, is_approved) VALUES (?, ?, 'admin', 1)",
        ("josef", hash_password("1234"))
    )

# Decode JWT and return user info (username + role)
def get_current_user(credentials: HTTPAuthorizationCredentials = Depends(security)):
    try:
        payload = jwt.decode(credentials.credentials, JWT_SECRET, algorithms=[JWT_ALGO])
        return {"username": payload["sub"], "role": payload["role"]}
    except jwt.ExpiredSignatureError:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Token expired! Login again.")
    except jwt.InvalidTokenError:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Invalid token!")

# Bouncer for Admin-only routes
def require_admin(user: dict = Depends(get_current_user)):
    if user["role"] != "admin":
        raise HTTPException(status_code=403, detail="Admin access required!")
    return user

# 1. Sign Up -> Account created in PENDING state (is_approved = 0)
@app.post("/signup")
def signup(username: str, password: str):
    clean_user = username.strip()
    if len(clean_user) < 3 or len(password) < 4:
        raise HTTPException(status_code=400, detail="Username min 3 chars & password min 4 chars")
    try:
        with get_db() as conn:
            conn.execute(
                "INSERT INTO users (username, password_hash, role, is_approved) VALUES (?, ?, 'staff', 0)",
                (clean_user, hash_password(password))
            )
        return {"status": f"Signup submitted for '{clean_user}'! Wait for Admin (josef) approval."}
    except sqlite3.IntegrityError:
        raise HTTPException(status_code=400, detail="Username already exists")

# 2. Login -> Blocks unapproved users even if password is right
@app.post("/login")
def login(username: str, password: str):
    with get_db() as conn:
        user = conn.execute(
            "SELECT * FROM users WHERE username = ? AND password_hash = ?",
            (username.strip(), hash_password(password))
        ).fetchone()
    if not user:
        raise HTTPException(status_code=401, detail="Wrong username or password")
    if user["is_approved"] == 0:
        raise HTTPException(status_code=403, detail="Account pending Admin approval! Contact josef.")

    expire = datetime.now(timezone.utc) + timedelta(minutes=30)
    token = jwt.encode(
        {"sub": user["username"], "role": user["role"], "exp": expire},
        JWT_SECRET,
        algorithm=JWT_ALGO
    )
    return {"access_token": token, "username": user["username"], "role": user["role"]}

# 3. Admin-Only: View all users & approval status
@app.get("/users", dependencies=[Depends(require_admin)])
def list_users():
    with get_db() as conn:
        rows = conn.execute("SELECT id, username, role, is_approved FROM users").fetchall()
        return [dict(row) for row in rows]

# 4. Admin-Only: Approve a user
@app.put("/users/{user_id}/approve", dependencies=[Depends(require_admin)])
def approve_user(user_id: int):
    with get_db() as conn:
        conn.execute("UPDATE users SET is_approved = 1 WHERE id = ?", (user_id,))
    return {"status": f"User #{user_id} approved!"}

# 4B. Admin-Only: Reject / Delete a user
@app.delete("/users/{user_id}", dependencies=[Depends(require_admin)])
def reject_user(user_id: int):
    with get_db() as conn:
        user = conn.execute("SELECT role FROM users WHERE id = ?", (user_id,)).fetchone()
        if user and user["role"] == "admin":
            raise HTTPException(status_code=400, detail="Cannot reject/delete an Admin account!")
        conn.execute("DELETE FROM users WHERE id = ?", (user_id,))
    return {"status": f"User #{user_id} rejected and removed!"}

# 5. Place Order (Public)
@app.post("/order")
def place_order(item_id: int, quantity: int):
    if item_id not in menu:
        return {"error": "Invalid item"}
    item_name = menu[item_id]["item"]
    total = menu[item_id]["price"] * quantity
    with get_db() as conn:
        cursor = conn.execute(
            "INSERT INTO orders (item_name, quantity, total_amount) VALUES (?, ?, ?)",
            (item_name, quantity, total)
        )
        order_id = cursor.lastrowid
    return {
        "status": f"Order #{order_id} Confirmed",
        "item": item_name,
        "quantity": quantity,
        "total_amount": f"₹{total}"
    }

# 6. View Orders (Any approved logged-in user)
@app.get("/orders", dependencies=[Depends(get_current_user)])
def get_all_orders():
    with get_db() as conn:
        rows = conn.execute("SELECT * FROM orders ORDER BY id DESC").fetchall()
        return [dict(row) for row in rows]

# 7. Delete Order (Admin-Only! Staff can view orders, only Admin can delete)
@app.delete("/orders/{order_id}", dependencies=[Depends(require_admin)])
def delete_order(order_id: int):
    with get_db() as conn:
        conn.execute("DELETE FROM orders WHERE id = ?", (order_id,))
    return {"status": f"Order #{order_id} Deleted"}