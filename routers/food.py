from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from database import get_db
from models import FoodItem
from schemas import FoodInput
from dependencies import admin_user, current_user

router=APIRouter(prefix="/api/food",tags=["food"])
@router.get("")
def list_food(db:Session=Depends(get_db), user=Depends(current_user)):
    q=db.query(FoodItem)
    if user.role!="admin": q=q.filter(FoodItem.available==True)
    return q.order_by(FoodItem.category,FoodItem.name).all()
@router.get("/{food_id}")
def get_food(food_id:int,db:Session=Depends(get_db),_=Depends(current_user)):
    f=db.get(FoodItem,food_id)
    if not f or not f.available: raise HTTPException(404,"Food item not found")
    return f
@router.post("",status_code=201)
def create_food(data:FoodInput,db:Session=Depends(get_db),_=Depends(admin_user)):
    if db.query(FoodItem).filter(FoodItem.name.ilike(data.name)).first(): raise HTTPException(409,"Food item name already exists")
    f=FoodItem(**data.model_dump());db.add(f);db.commit();db.refresh(f);return f
@router.put("/{food_id}")
def update_food(food_id:int,data:FoodInput,db:Session=Depends(get_db),_=Depends(admin_user)):
    f=db.get(FoodItem,food_id)
    if not f: raise HTTPException(404,"Food item not found")
    for k,v in data.model_dump().items(): setattr(f,k,v)
    db.commit();db.refresh(f);return f
@router.delete("/{food_id}",status_code=204)
def delete_food(food_id:int,db:Session=Depends(get_db),_=Depends(admin_user)):
    f=db.get(FoodItem,food_id)
    if not f: raise HTTPException(404,"Food item not found")
    f.available=False;db.commit()
