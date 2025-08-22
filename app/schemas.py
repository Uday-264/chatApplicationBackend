from sqlmodel import SQLModel
from typing import Optional
import uuid

class UserCreate(SQLModel):
    username: str
    email: str
    password: str

class UserRead(SQLModel):
    id: uuid.UUID
    username: str
    email: str

class Token(SQLModel):
    access_token: str
    token_type: str = "bearer"

class Login(SQLModel):
    username: str
    password: str

class MessageCreate(SQLModel):
    room: str = "global"
    content: str

class MessageRead(SQLModel):
    id: uuid.UUID
    room: str
    content: str
    sender_id: uuid.UUID