from fastapi import FastAPI, Depends, HTTPException, status
from fastapi.security import APIKeyHeader
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.future import select
import models, schemas, auth
from database import get_db

app = FastAPI(title="school managing system")
header_scheme = APIKeyHeader(name="Authorization", description="Başına 'Bearer ' ekleyerek tokenı girin")
# --- LOGIN (Giriş Yap ve Token Al) ---
@app.post("/login", response_model=schemas.Token)
async def login(user_credentials: schemas.LoginRequest, db: AsyncSession = Depends(get_db)):
    # 1. Kullanıcıyı bul
    query = select(models.User).where(models.User.email == user_credentials.email)
    result = await db.execute(query)
    user = result.scalars().first()

    # 2. Kontrol et
    if not user or not auth.verify_password(user_credentials.password, user.password):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="E-posta veya şifre hatalı"
        )

    # 3. Token üret (İçine email ve rol bilgisini koyalım)
    access_token = auth.create_access_token(data={"sub": user.email, "role": user.role})
    
    return {"access_token": access_token, "token_type": "bearer"}

# --- CREATE USER (Sadece Admin Yeni Kullanıcı Ekleyebilir) ---
@app.post("/admin/create-user", response_model=schemas.UserResponse)
async def create_user(
    user_in: schemas.UserCreate, 
    db: AsyncSession = Depends(get_db),
    token: str = Depends(header_scheme),
    current_user: dict = Depends(auth.get_current_user)
):
    



    if current_user["role"] != "admin":
        raise HTTPException(
            status_code=403, 
            detail="Bu işlem için yetkiniz yok. Sadece Adminler kullanıcı ekleyebilir."
        )

    # 1. Email kontrolü
    query = select(models.User).where(models.User.email == user_in.email)
    result = await db.execute(query)
    if result.scalars().first():
        raise HTTPException(status_code=400, detail="Bu email zaten kayıtlı.")

    # 2. Kaydet
    hashed_pw = auth.get_password_hash(user_in.password)
    new_user = models.User(
        full_name=user_in.full_name,
        email=user_in.email,
        password=hashed_pw,
        role=user_in.role
    )
    
    db.add(new_user)
    await db.commit()
    await db.refresh(new_user)
    return new_user