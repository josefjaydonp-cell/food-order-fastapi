from typing import Optional
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from database import get_db
from models import User
from schemas import Credentials
from auth import hash_password, verify_password, create_token
from dependencies import current_user

router = APIRouter(prefix="/api/auth", tags=["authentication"])

class RegisterRequest(Credentials):
    role: Optional[str] = "user"

@router.post("/register", status_code=201)
def register(data: RegisterRequest, db: Session = Depends(get_db)):
    username = data.username.strip()
    if db.query(User).filter(User.username.ilike(username)).first():
        raise HTTPException(409, "Username already registered")
    
    # User account -> direct approved; Admin account -> pending approval
    requested_role = (data.role or "user").strip().lower()
    if requested_role == "admin":
        role = "admin"
        status = "pending"
        msg = "Admin registration received. An existing administrator must approve your account."
    else:
        role = "user"
        status = "approved"
        msg = "Account created! You can sign in right away."

    user = User(username=username, password_hash=hash_password(data.password), role=role, status=status)
    db.add(user)
    db.commit()
    db.refresh(user)
    return {"id": user.id, "username": user.username, "role": user.role, "status": user.status, "message": msg}

@router.post("/login")
def login(data: Credentials, db: Session = Depends(get_db)):
    user = db.query(User).filter(User.username.ilike(data.username.strip())).first()
    if not user or not verify_password(data.password, user.password_hash):
        raise HTTPException(401, "Incorrect username or password")
    if user.status != "approved":
        raise HTTPException(403, "Your account is awaiting administrator approval")
    return {"access_token": create_token(user), "token_type": "bearer", "user": {"id": user.id, "username": user.username, "role": user.role}}

@router.get("/me")
def me(user=Depends(current_user)):
    return {"id": user.id, "username": user.username, "role": user.role, "status": user.status, "created_at": user.created_at}