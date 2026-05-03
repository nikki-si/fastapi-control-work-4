from pydantic import BaseModel, EmailStr, conint, constr
from typing import Optional

# --- Схемы для Product ---
class ProductBase(BaseModel):
    title: str
    price: float
    count: int
    description: str = ''

class ProductCreate(ProductBase):
    pass

class ProductOut(ProductBase):
    id: int
    description: Optional[str] = None

    class Config:
        from_attributes = True

# --- Схемы для User ---
class UserBase(BaseModel):
    username: str
    age: conint(gt=18)
    email: EmailStr
    password: constr(min_length=8, max_length=16)
    phone: Optional[str] = 'Unknown'

class UserCreate(UserBase):
    pass

class UserOut(UserBase):
    id: int

    class Config:
        from_attributes = True

# --- Модель ошибки ---
class ErrorResponse(BaseModel):
    detail: str
    status_code: int
