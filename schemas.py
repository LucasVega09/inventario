from pydantic import BaseModel, Field


class CategoryCreate(BaseModel):
    name: str


class Category(CategoryCreate):
    category_id: int

class ProductCreate(BaseModel):
    name: str = Field(min_length=1, max_length=100)
    price: float = Field(gt=0)
    min_stock: int = Field(default=0, ge=0)
    category_id: int


class Product(ProductCreate):
    id: int
    category_name: str