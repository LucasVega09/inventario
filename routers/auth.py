from fastapi import APIRouter, Depends, HTTPException, status
from fastapi.security import OAuth2PasswordRequestForm
from sqlalchemy import text
from sqlalchemy.exc import IntegrityError

from database import engine
from schemas import Token, User, UserCreate
from security import (
    create_access_token,
    get_current_user,
    hash_password,
    verify_password,
)

router = APIRouter(prefix="/auth", tags=["auth"])


@router.post("/register", response_model=User, status_code=status.HTTP_201_CREATED)
def register(user: UserCreate):
    try:
        with engine.begin() as conn:
            result = conn.execute(
                text(
                    "INSERT INTO users (username, email, password_hash) "
                    "VALUES (:username, :email, :password_hash)"
                ),
                {
                    "username": user.username,
                    "email": user.email,
                    "password_hash": hash_password(user.password),
                },
            )
            new_id = result.lastrowid
    except IntegrityError:
        raise HTTPException(status_code=409, detail="El usuario o el correo ya existe")
    return {
        "user_id": new_id,
        "username": user.username,
        "email": user.email,
        "disabled": False,
    }


@router.post("/login", response_model=Token)
def login(form: OAuth2PasswordRequestForm = Depends()):
    with engine.connect() as conn:
        row = conn.execute(
            text(
                "SELECT user_id, password_hash, disabled "
                "FROM users WHERE username = :username"
            ),
            {"username": form.username},
        ).first()

    if row is None or not verify_password(form.password, row.password_hash):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Usuario o contraseña incorrectos",
            headers={"WWW-Authenticate": "Bearer"},
        )
    if row.disabled:
        raise HTTPException(status_code=403, detail="Usuario inactivo")

    return {"access_token": create_access_token(row.user_id), "token_type": "bearer"}


@router.get("/me", response_model=User)
def me(current_user: dict = Depends(get_current_user)):
    return current_user