from fastapi import APIRouter,Depends,HTTPException
from sqlalchemy.orm import Session,joinedload
from database import get_db
from models import Order
from schemas import OrderInput,StatusInput
from dependencies import current_user,admin_user
from services.order_service import place,order_dict,STATUSES

router=APIRouter(prefix="/api/orders",tags=["orders"])
@router.post("",status_code=201)
def create(data:OrderInput,db:Session=Depends(get_db),user=Depends(current_user)):
    return order_dict(place(db,user,data.items))
@router.get("")
def list_orders(db:Session=Depends(get_db),user=Depends(current_user)):
    q=db.query(Order).options(joinedload(Order.user),joinedload(Order.items)).order_by(Order.created_at.desc())
    if user.role!="admin": q=q.filter(Order.user_id==user.id)
    return [order_dict(o) for o in q.all()]
@router.get("/{order_id}")
def get_order(order_id:int,db:Session=Depends(get_db),user=Depends(current_user)):
    o=db.query(Order).options(joinedload(Order.user),joinedload(Order.items)).filter(Order.id==order_id).first()
    if not o: raise HTTPException(404,"Order not found")
    if user.role!="admin" and o.user_id!=user.id: raise HTTPException(403,"You cannot view this order")
    return order_dict(o)
@router.put("/{order_id}/status")
def change_status(order_id:int,data:StatusInput,db:Session=Depends(get_db),_=Depends(admin_user)):
    if data.status not in STATUSES: raise HTTPException(422,"Invalid order status")
    o=db.get(Order,order_id)
    if not o: raise HTTPException(404,"Order not found")
    if o.status in {"Completed","Cancelled"} and data.status!=o.status: raise HTTPException(409,"Finalized orders cannot be changed")
    o.status=data.status;db.commit();return {"id":o.id,"status":o.status}
@router.delete("/{order_id}",status_code=204)
def delete_order(order_id:int,db:Session=Depends(get_db),_=Depends(admin_user)):
    o=db.get(Order,order_id)
    if not o: raise HTTPException(404,"Order not found")
    if o.status!="Cancelled": raise HTTPException(409,"Cancel the order before deleting it")
    db.delete(o);db.commit()
