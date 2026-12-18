from fastapi import APIRouter, HTTPException, status
from sqlalchemy import text
from sqlalchemy.exc import IntegrityError

from database import engine
from schemas import Product, ProductCreate

router = APIRouter(prefix="/products", tags=["products"])

BASE_SELECT = """
    SELECT p.id, p.name, p.price, p.min_stock, p.category_id,
        c.name AS category_name
    FROM products p
    JOIN categories c ON c.category_id = p.category_id
"""


def category_exists(conn, category_id: int) -> bool:
    row = conn.execute(
        text("SELECT 1 FROM categories WHERE category_id = :id"), {"id": category_id}
    ).first()
    return row is not None


def find_product(conn, product_id: int):
    row = conn.execute(
        text(BASE_SELECT + " WHERE p.id = :id"), {"id": product_id}
    ).first()
    return dict(row._mapping) if row else None


@router.get("/", response_model=list[Product])
def get_products(category_id: int | None = None):
    query = BASE_SELECT
    params = {}
    if category_id is not None:
        query += " WHERE p.category_id = :category_id"
        params["category_id"] = category_id
    query += " ORDER BY p.id"

    with engine.connect() as conn:
        rows = conn.execute(text(query), params)
        return [dict(row._mapping) for row in rows]


@router.get("/{product_id}", response_model=Product)
def get_product(product_id: int):
    with engine.connect() as conn:
        product = find_product(conn, product_id)
    if product is None:
        raise HTTPException(status_code=404, detail="Producto no encontrado")
    return product


@router.post("/", response_model=Product, status_code=status.HTTP_201_CREATED)
def create_product(product: ProductCreate):
    with engine.begin() as conn:
        if not category_exists(conn, product.category_id):
            raise HTTPException(status_code=400, detail="La categoría indicada no existe")
        result = conn.execute(
            text(
                "INSERT INTO products (name, price, min_stock, category_id) "
                "VALUES (:name, :price, :min_stock, :category_id)"
            ),
            product.model_dump(),
        )
        return find_product(conn, result.lastrowid)


@router.put("/{product_id}", response_model=Product)
def update_product(product_id: int, product: ProductCreate):
    with engine.begin() as conn:
        if find_product(conn, product_id) is None:
            raise HTTPException(status_code=404, detail="Producto no encontrado")
        if not category_exists(conn, product.category_id):
            raise HTTPException(status_code=400, detail="La categoría indicada no existe")
        conn.execute(
            text(
                "UPDATE products SET name = :name, price = :price, "
                "min_stock = :min_stock, category_id = :category_id WHERE id = :id"
            ),
            {**product.model_dump(), "id": product_id},
        )
        return find_product(conn, product_id)


@router.delete("/{product_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_product(product_id: int):
    try:
        with engine.begin() as conn:
            result = conn.execute(
                text("DELETE FROM products WHERE id = :id"), {"id": product_id}
            )
    except IntegrityError:
        raise HTTPException(
            status_code=409,
            detail="No se puede eliminar: el producto tiene movimientos registrados",
        )
    if result.rowcount == 0:
        raise HTTPException(status_code=404, detail="Producto no encontrado")