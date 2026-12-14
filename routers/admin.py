from fastapi import APIRouter,Depends
from sqlalchemy.orm import Session,joinedload
from sqlalchemy import func
from database import get_db
from models import User,FoodItem,Order
from dependencies import admin_user
from services.order_service import order_dict

router=APIRouter(prefix="/api/admin",tags=["admin"])
@router.get("/statistics")
def statistics(db:Session=Depends(get_db),_=Depends(admin_user)):
    return {"users":db.query(User).count(),"pending_users":db.query(User).filter(User.status=="pending").count(),"approved_users":db.query(User).filter(User.status=="approved").count(),"food_items":db.query(FoodItem).count(),"orders":db.query(Order).count(),"revenue":db.query(func.coalesce(func.sum(Order.total_amount),0)).filter(Order.status!="Cancelled").scalar()}
@router.get("/dashboard")
def dashboard(db:Session=Depends(get_db),_=Depends(admin_user)):
    stats=statistics(db, _)
    recent=db.query(Order).options(joinedload(Order.user),joinedload(Order.items)).order_by(Order.created_at.desc()).limit(8).all()
    return {**stats,"recent_orders":[order_dict(o) for o in recent]}
@router.get("/revenue")
def revenue(db:Session=Depends(get_db),_=Depends(admin_user)):
    rows=db.query(func.date(Order.created_at),func.sum(Order.total_amount)).filter(Order.status!="Cancelled").group_by(func.date(Order.created_at)).order_by(func.date(Order.created_at).desc()).limit(30).all()
    return [{"date":day,"revenue":amount} for day,amount in rows]
