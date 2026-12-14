import os
from pathlib import Path
from contextlib import asynccontextmanager
from dotenv import load_dotenv
load_dotenv()
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse
from database import Base,engine,SessionLocal
from models import User,FoodItem
from auth import hash_password
from routers import auth as auth_router,users,food,orders,admin

ROOT=Path(__file__).parent
SEED=[("Chicken Biryani","Aromatic basmati rice with tender chicken and warming spices.",220,"Biryani","https://images.unsplash.com/photo-1563379091339-03246963d96c?w=900"),("Veg Fried Rice","Wok tossed rice with seasonal vegetables.",150,"Rice","https://images.unsplash.com/photo-1603133872878-684f208fb84b?w=900"),("Paneer Butter Masala","Paneer simmered in a creamy tomato and butter gravy.",180,"North Indian","https://images.unsplash.com/photo-1631452180519-c014fe946bc7?w=900"),("Chicken Fried Rice","Smoky wok rice with chicken, egg and vegetables.",190,"Rice","https://images.unsplash.com/photo-1512058564366-18510be2db19?w=900"),("Masala Dosa","Crisp dosa with spiced potato, sambar and chutneys.",80,"South Indian","https://images.unsplash.com/photo-1589301760014-d929f3979dbc?w=900"),("Veg Meals","A homestyle selection served with rice, curry and sides.",120,"Meals","https://images.unsplash.com/photo-1547592180-85f173990554?w=900")]
@asynccontextmanager
async def lifespan(app:FastAPI):
    Base.metadata.create_all(bind=engine)
    db=SessionLocal()
    for name,description,price,category,image in SEED:
        if not db.query(FoodItem).filter(FoodItem.name==name).first(): db.add(FoodItem(name=name,description=description,price=price,category=category,image=image))
    admin_name=os.getenv("INITIAL_ADMIN_USERNAME"); admin_password=os.getenv("INITIAL_ADMIN_PASSWORD")
    if admin_name and admin_password and len(admin_password)>=12 and not db.query(User).filter(User.role=="admin").first():
        db.add(User(username=admin_name,password_hash=hash_password(admin_password),role="admin",status="approved"))
    db.commit();db.close()
    yield

app=FastAPI(title="Saffron & Slate Food Ordering",version="1.0.0",lifespan=lifespan)
origins=[x.strip() for x in os.getenv("CORS_ORIGINS","http://localhost:8000,http://127.0.0.1:8000").split(",")]
app.add_middleware(CORSMiddleware,allow_origins=origins,allow_credentials=True,allow_methods=["GET","POST","PUT","DELETE"],allow_headers=["Authorization","Content-Type"])
app.mount("/static",StaticFiles(directory=ROOT/"static"),name="static")
for r in [auth_router.router,users.router,food.router,orders.router,admin.router]: app.include_router(r)
@app.get("/",include_in_schema=False)
def home(): return FileResponse(ROOT/"templates"/"index.html")
@app.get("/health")
def health(): return {"status":"ok"}
