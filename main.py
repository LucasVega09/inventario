from fastapi import FastAPI, HTTPException
from sqlalchemy import text
from database import engine
from routers import categories, products

app = FastAPI(title="Inventario")
app.include_router(categories.router)
app.include_router(products.router)

@app.get("/")
def root():
    return {"mensaje": "API de inventario funcionando"}


@app.get("/check/db")
def check_db():
    try:
        with engine.connect() as conn:
            db_name = conn.execute(text("SELECT DATABASE()")).scalar()
        return {"conexion": "ok", "base_de_datos": db_name}
    except Exception as e:
        print(e)  # solo mientras desarrollas, para ver el error real en la terminal
        raise HTTPException(status_code=503, detail="No se pudo conectar a la base de datos")