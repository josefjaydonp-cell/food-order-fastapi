import secrets
from fastapi import HTTPException
from sqlalchemy.orm import Session, joinedload
from models import Order,OrderItem,FoodItem,User

STATUSES={"Pending","Confirmed","Preparing","Ready","Completed","Cancelled"}
def order_dict(o):
    return {"id":o.id,"order_code":o.order_code,"user_id":o.user_id,"username":o.user.username,"status":o.status,"total_amount":o.total_amount,"created_at":o.created_at,"items":[{"food_id":x.food_id,"name":x.name,"unit_price":x.unit_price,"quantity":x.quantity,"line_total":round(x.unit_price*x.quantity,2)} for x in o.items]}
def place(db:Session,user:User,lines):
    ids={line.food_id for line in lines}
    foods={f.id:f for f in db.query(FoodItem).filter(FoodItem.id.in_(ids),FoodItem.available==True).all()}
    if len(foods)!=len(ids): raise HTTPException(400,"One or more items are unavailable")
    total=round(sum(foods[x.food_id].price*x.quantity for x in lines),2)
    o=Order(order_code="FD-"+secrets.token_hex(5).upper(),user_id=user.id,status="Pending",total_amount=total)
    for line in lines:
        f=foods[line.food_id];o.items.append(OrderItem(food_id=f.id,name=f.name,unit_price=f.price,quantity=line.quantity))
    db.add(o);db.commit();db.refresh(o)
    return db.query(Order).options(joinedload(Order.user),joinedload(Order.items)).filter(Order.id==o.id).first()
