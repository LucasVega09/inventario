import os
from dotenv import load_dotenv
from sqlalchemy import create_engine
from sqlalchemy.engine import URL

#esto obtiene el archivo .env
load_dotenv()

#se crea una URL en base a los datos que se obtienen del .env
DATABASE_URL = URL.create(
    "mysql+pymysql",
    username=os.getenv("DB_USER"),
    password=os.getenv("DB_PASSWORD"),
    host=os.getenv("DB_HOST"),
    port=int(os.getenv("DB_PORT", 3306)),
    database=os.getenv("DB_NAME"),
)
#se guarda la url creada de database_url a engine (administra la conexion)
engine = create_engine(DATABASE_URL)