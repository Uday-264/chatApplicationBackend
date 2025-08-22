from fastapi import APIRouter,Depends,HTTPException,status
from sqlalchemy.ext.asyncio import AsyncSession
from sqlmodel import select
from ..database import get_session
from ..models import User
from ..schemas import UserCreate,UserRead,Login,Token
from ..auth import hash_password,verify_password,create_access_token

router=APIRouter()

@router.post("/signup",response_model=UserRead,status_code=201)
async def signup(payload:UserCreate,session:AsyncSession=Depends(get_session)):
    # check username or email already exists or not
    existing=await session.execute(select(User).where(User.username==payload.username or User.email==payload.email))
    if existing.scalar_one_or_none():
        raise HTTPException(status_code=400,detail="username or email already exists")
    user=User(username=payload.username,email=payload.email,password=hash_password(payload.password))
    session.add(user)
    await session.commit()
    await session.refresh(user)
    return user

@router.post("/login",response_model=Token)
async def login(payload:Login,session:AsyncSession=Depends(get_session)):
    statement=select(User).where(User.username==payload.username)
    res=await session.execute(statement)
    user=res.scalar_one_or_none()
    if not user:
        raise HTTPException(status_code=404,detail="username not found")
    if not verify_password(payload.password,user.password):
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED,detail="incorrect password,plesae try again")
    token=create_access_token(user.username)
    return {"access_token": token, "token_type": "bearer"}
