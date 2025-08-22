from datetime import datetime,timezone,timedelta
from typing import Optional
from jose import jwt,JWTError
from passlib.context import CryptContext
from fastapi import Depends,HTTPException,status
from fastapi.security import OAuth2PasswordBearer
from sqlalchemy.ext.asyncio import AsyncSession
from sqlmodel import select
from .models import User
from .config import settings
from .database import get_session

pwd_context=CryptContext(schemes=["bcrypt"],deprecated="auto")
oauth2schme=OAuth2PasswordBearer(tokenUrl='/auth/login')

def hash_password(password:str)->str:
    return pwd_context.hash(password)

def verify_password(plain_password:str,hashed_password)->bool:
    return pwd_context.verify(plain_password,hashed_password)

def create_access_token(sub:str)->str:
    expiry=datetime.now(timezone.utc) + timedelta(minutes=settings.ACCESS_TOKEN_EXPIRE_MINUTES)
    payload={"sub":sub,"exp":expiry}
    return jwt.encode(payload,settings.JWT_SECRET_KEY,algorithm=settings.JWT_ALG)

async def get_current_user(
    token:str=Depends(oauth2schme),
    session:AsyncSession=Depends(get_session)
)->User:
    credentials_exception = HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail="Could not validate credentials",
        headers={"WWW-Authenticate": "Bearer"},
    )
    try:
        payload=jwt.decode(token,settings.JWT_SECRET_KEY,algorithms=[settings.JWT_ALG])
        username:Optional[str]=payload.get('sub')
        if not username:
            raise credentials_exception
    except JWTError:
        raise credentials_exception
    stmt=select(User).where(User.username==username)
    res=await session.execute(stmt)
    user=res.scalar_one_or_none()
    if not user:
        raise credentials_exception
    return user



async def get_user_from_token(token:str,session:AsyncSession=Depends(get_session)):
    try:
        payload=jwt.decode(token,settings.JWT_SECRET_KEY,algorithms=[settings.JWT_ALG])
        username=payload.get('sub')
        if not username:
            return None
        stmt=select(User).where(User.username==username)
        res=await session.execute(stmt)
        return res.scalar_one_or_none()
    except JWTError:
        return None