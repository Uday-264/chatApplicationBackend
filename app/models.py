from __future__ import annotations
from pydantic.type_adapter import P
from sqlmodel import SQLModel,Field,Relationship
from sqlalchemy import Column
import sqlalchemy.dialects.postgresql as pg
from typing import Optional,List
from datetime import datetime, timezone
import uuid

class User(SQLModel,table=True):
    __tablename__="users"

    id:uuid.UUID=Field(
        default_factory=uuid.uuid4,
        sa_column=Column(pg.UUID(as_uuid=True),primary_key=True,nullable=False),
        index=True
    )
    username:str=Field(index=True,unique=True,nullable=False,max_length=20)
    email:str=Field(index=True,unique=True,nullable=False,max_length=100)
    password:str=Field(nullable=False)

    messages:List["Message"]=Relationship(back_populates="sender")

class Message(SQLModel,table=True):
    __tablename__="messages"

    id:uuid.UUID=Field(
        default_factory=uuid.uuid4,
        sa_column=Column(pg.UUID(as_uuid=True),primary_key=True,nullable=False),
        index=True
    )
    sender_id:uuid.UUID=Field(foreign_key="users.id",nullable=False,index=True)
    receiver_id: uuid.UUID = Field(foreign_key="users.id",nullable=False,index=True)
    content: str = Field(nullable=False)
    created_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))

    sender:"User"=Relationship(back_populates="messages")
