from fastapi import FastAPI, HTTPException, Request, Depends
from fastapi.responses import JSONResponse
from sqlalchemy.orm import Session
from app.database import engine, get_db, Base
from app.models import Product, User
from app.schemas import ProductCreate, ProductOut, UserCreate, UserOut, ErrorResponse
from app.exceptions import CustomExceptionA, CustomExceptionB
from itertools import count
from threading import Lock

app = FastAPI()

# ========== Обработчики пользовательских исключений ==========

@app.exception_handler(CustomExceptionA)
async def custom_a_handler(request: Request, exc: CustomExceptionA):
    return JSONResponse(
        status_code=exc.status_code,
        content={"detail": exc.detail, "status_code": exc.status_code},
    )

@app.exception_handler(CustomExceptionB)
async def custom_b_handler(request: Request, exc: CustomExceptionB):
    return JSONResponse(
        status_code=exc.status_code,
        content={"detail": exc.detail, "status_code": exc.status_code},
    )

# Обработчик ошибок валидации Pydantic
from fastapi.exceptions import RequestValidationError

@app.exception_handler(RequestValidationError)
async def validation_exception_handler(request: Request, exc: RequestValidationError):
    errors = exc.errors()
    return JSONResponse(
        status_code=422,
        content={"detail": "Validation error", "errors": errors},
    )

# ========== In-memory хранилище пользователей ==========
_users_db: dict[int, dict] = {}
_id_seq = count(start=1)
_id_lock = Lock()

def next_user_id():
    with _id_lock:
        return next(_id_seq)

# ========== Эндпоинты ==========

# --- Product (работа с БД) ---
@app.post("/products", response_model=ProductOut, status_code=201)
def create_product(product: ProductCreate, db: Session = Depends(get_db)):
    db_product = Product(**product.model_dump())
    db.add(db_product)
    db.commit()
    db.refresh(db_product)
    return db_product

@app.get("/products/{product_id}", response_model=ProductOut)
def get_product(product_id: int, db: Session = Depends(get_db)):
    prod = db.query(Product).filter(Product.id == product_id).first()
    if prod is None:
        raise CustomExceptionB(detail="Product not found")
    return prod

# --- User (in-memory) ---
@app.post("/users", response_model=UserOut, status_code=201)
def create_user(user: UserCreate):
    for existing in _users_db.values():
        if existing["username"] == user.username:
            raise CustomExceptionA(detail="Username already exists")
    user_id = next_user_id()
    _users_db[user_id] = user.model_dump()
    return {"id": user_id, **_users_db[user_id]}

@app.get("/users/{user_id}", response_model=UserOut)
def get_user(user_id: int):
    if user_id not in _users_db:
        raise CustomExceptionB(detail="User not found")
    return {"id": user_id, **_users_db[user_id]}

@app.delete("/users/{user_id}", status_code=204)
def delete_user(user_id: int):
    if _users_db.pop(user_id, None) is None:
        raise CustomExceptionB(detail="User not found")
    return JSONResponse(status_code=204, content=None)
