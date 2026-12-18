from pydantic import BaseModel, Field

#clases para las categorias
class CategoryCreate(BaseModel):
    name: str


class Category(CategoryCreate):
    category_id: int

#clases para los productos
class ProductCreate(BaseModel):
    name: str = Field(min_length=1, max_length=100)
    price: float = Field(gt=0)
    min_stock: int = Field(default=0, ge=0)
    category_id: int


class Product(ProductCreate):
    id: int
    category_name: str
    

#clases de usuarios
class UserCreate(BaseModel):
    username: str = Field(min_length=3, max_length=50)
    email: str
    password: str = Field(min_length=8, max_length=72)


class User(BaseModel):
    user_id: int
    username: str
    email: str
    disabled: bool


class Token(BaseModel):
    access_token: str
    token_type: str