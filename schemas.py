from pydantic import BaseModel, EmailStr
from typing import Optional

# --- KULLANICI ŞEMALARI ---
class UserBase(BaseModel):
    full_name: str
    email: EmailStr
    role: str # 'admin', 'teacher', 'student'

class UserCreate(UserBase):
    password: str # Kayıt olurken şifre lazım

class UserResponse(UserBase):
    id: int # Geriye dönerken şifre yok, sadece ID ve temel bilgiler

    class Config:
        from_attributes = True # SQLAlchemy modellerini Pydantic'e çevirmek için

# --- LOGIN VE TOKEN ŞEMALARI ---
class LoginRequest(BaseModel):
    email: EmailStr
    password: str

class Token(BaseModel):
    access_token: str
    token_type: str

class TokenData(BaseModel):
    email: Optional[str] = None