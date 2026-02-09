from jose import jwt
from datetime import datetime, timedelta
import os
import bcrypt
from fastapi import Depends, HTTPException, status
from fastapi.security import OAuth2PasswordBearer
from jose import JWTError, jwt


# Ayarlar
SECRET_KEY = os.getenv("JWT_SECRET", "cok_gizli_anahtar")
ALGORITHM = "HS256"

oauth2_scheme = OAuth2PasswordBearer(tokenUrl="login")

async def get_current_user(token: str = Depends(oauth2_scheme)):
    credentials_exception = HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail="Geçersiz kimlik bilgileri",
        headers={"WWW-Authenticate": "Bearer"},
    )
    try:
        # Token'ı çözüyoruz
        payload = jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])
        email: str = payload.get("sub")
        role: str = payload.get("role") # Token üretirken içine role de koymuştuk
        if email is None:
            raise credentials_exception
        return {"email": email, "role": role}
    except JWTError:
        raise credentials_exception


def get_password_hash(password: str):
    # Şifreyi byte formatına çevir
    password_bytes = password.encode('utf-8')
    # Tuz (salt) oluştur ve hashle
    salt = bcrypt.gensalt()
    hashed = bcrypt.hashpw(password_bytes, salt)
    # Veritabanına kaydetmek için string'e çevirip dön
    return hashed.decode('utf-8')

def verify_password(plain_password: str, hashed_password: str):
    # Düz şifre ve hashlenmiş şifreyi karşılaştır
    return bcrypt.checkpw(
        plain_password.encode('utf-8'), 
        hashed_password.encode('utf-8')
    )

def create_access_token(data: dict):
    to_encode = data.copy()
    expire = datetime.utcnow() + timedelta(minutes=1440)
    to_encode.update({"exp": expire})
    return jwt.encode(to_encode, SECRET_KEY, algorithm=ALGORITHM)