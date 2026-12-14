from pydantic import BaseModel, Field, ConfigDict

class Credentials(BaseModel):
    username: str = Field(min_length=3, max_length=40, pattern=r"^[A-Za-z0-9_.-]+$")
    password: str = Field(min_length=8, max_length=128)
class FoodInput(BaseModel):
    name: str = Field(min_length=2, max_length=100)
    description: str = Field(default="", max_length=1000)
    price: float = Field(gt=0, le=100000)
    category: str = Field(default="Main course", max_length=40)
    image: str = Field(default="", max_length=500)
    available: bool = True
class FoodOut(FoodInput):
    id: int
    model_config = ConfigDict(from_attributes=True)
class CartLine(BaseModel):
    food_id: int
    quantity: int = Field(ge=1, le=99)
class OrderInput(BaseModel):
    items: list[CartLine] = Field(min_length=1, max_length=30)
class StatusInput(BaseModel):
    status: str
