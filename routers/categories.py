from fastapi import APIRouter, HTTPException, status
from sqlalchemy import text
from sqlalchemy.exc import IntegrityError

from database import engine
from schemas import Category, CategoryCreate

router = APIRouter(prefix="/categories", tags=["categories"])


@router.get("/", response_model=list[Category])
def get_categories():
    with engine.connect() as conn:
        rows = conn.execute(text("SELECT category_id, name FROM categories ORDER BY category_id"))
        return [dict(row._mapping) for row in rows]


@router.get("/{category_id}", response_model=Category)
def get_category(category_id: int):
    with engine.connect() as conn:
        row = conn.execute(
            text("SELECT category_id, name FROM categories WHERE category_id = :id"),
            {"id": category_id},
        ).first()
    if row is None:
        raise HTTPException(status_code=404, detail="Categoría no encontrada")
    return dict(row._mapping)


@router.post("/", response_model=Category, status_code=status.HTTP_201_CREATED)
def create_category(category: CategoryCreate):
    try:
        with engine.begin() as conn:
            result = conn.execute(
                text("INSERT INTO categories (name) VALUES (:name)"),
                {"name": category.name},
            )
            new_id = result.lastrowid
    except IntegrityError:
        raise HTTPException(status_code=409, detail="Ya existe una categoría con ese nombre")
    return {"category_id": new_id, "name": category.name}


@router.put("/{category_id}", response_model=Category)
def update_category(category_id: int, category: CategoryCreate):
    try:
        with engine.begin() as conn:
            result = conn.execute(
                text("UPDATE categories SET name = :name WHERE category_id = :id"),
                {"name": category.name, "id": category_id},
            )
    except IntegrityError:
        raise HTTPException(status_code=409, detail="Ya existe una categoría con ese nombre")
    if result.rowcount == 0:
        raise HTTPException(status_code=404, detail="Categoría no encontrada")
    return {"category_id": category_id, "name": category.name}


@router.delete("/{category_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_category(category_id: int):
    try:
        with engine.begin() as conn:
            result = conn.execute(
                text("DELETE FROM categories WHERE category_id = :id"),
                {"id": category_id},
            )
    except IntegrityError:
        raise HTTPException(
            status_code=409,
            detail="No se puede eliminar: la categoría tiene productos asociados",
        )
    if result.rowcount == 0:
        raise HTTPException(status_code=404, detail="Categoría no encontrada")