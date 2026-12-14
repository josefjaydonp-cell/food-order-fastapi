from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from database import get_db
from models import User
from dependencies import admin_user

router = APIRouter(prefix="/api/users", tags=["users"])
def user_dict(u): return {"id":u.id,"username":u.username,"role":u.role,"status":u.status,"created_at":u.created_at}
@router.get("")
def list_users(db:Session=Depends(get_db), _:User=Depends(admin_user)):
    return [user_dict(u) for u in db.query(User).order_by(User.created_at.desc()).all()]
@router.get("/pending")
def pending(db:Session=Depends(get_db), _:User=Depends(admin_user)):
    return [user_dict(u) for u in db.query(User).filter(User.status=="pending").all()]
@router.put("/{user_id}/approve")
def approve(user_id:int, db:Session=Depends(get_db), _:User=Depends(admin_user)):
    u=db.get(User,user_id)
    if not u: raise HTTPException(404,"User not found")
    if u.role=="admin": raise HTTPException(400,"Administrator accounts cannot be changed here")
    u.status="approved"; db.commit(); return user_dict(u)
@router.put("/{user_id}/reject")
def reject(user_id:int, db:Session=Depends(get_db), _:User=Depends(admin_user)):
    u=db.get(User,user_id)
    if not u: raise HTTPException(404,"User not found")
    if u.role=="admin": raise HTTPException(400,"Cannot reject an administrator")
    u.status="rejected"; db.commit(); return user_dict(u)
@router.delete("/{user_id}", status_code=204)
def remove(user_id:int, db:Session=Depends(get_db), _:User=Depends(admin_user)):
    u=db.get(User,user_id)
    if not u: raise HTTPException(404,"User not found")
    if u.role=="admin": raise HTTPException(400,"Cannot remove an administrator")
    # Keep historical orders linked to the account while immediately revoking access.
    u.status="rejected"; db.commit()
