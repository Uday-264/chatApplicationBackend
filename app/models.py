from __future__ import annotations
from sqlmodel import SQLModel, Field, Relationship, UniqueConstraint
from sqlalchemy import Column, DateTime
import sqlalchemy.dialects.postgresql as pg
from typing import List
from datetime import datetime, timezone
import uuid
import sqlalchemy.orm as sa_orm

class User(SQLModel, table=True):
    __tablename__ = "users"

    id: uuid.UUID = Field(
        default_factory=uuid.uuid4,
        sa_column=Column(pg.UUID(as_uuid=True), primary_key=True, nullable=False),
    )
    username: str = Field(index=True, unique=True, nullable=False, max_length=20)
    email: str = Field(index=True, unique=True, nullable=False, max_length=100)
    password: str = Field(nullable=False)


class Chat(SQLModel, table=True):
    __tablename__ = "chats"

    id: uuid.UUID = Field(
        default_factory=uuid.uuid4,
        sa_column=Column(pg.UUID(as_uuid=True), primary_key=True, nullable=False),
    )
    user1_id: uuid.UUID = Field(foreign_key="users.id", nullable=False, index=True)
    user2_id: uuid.UUID = Field(foreign_key="users.id", nullable=False, index=True)

    __table_args__ = (
        UniqueConstraint("user1_id", "user2_id", name="uq_chat_user_pair"),
    )

    # Explicitly define the SQLAlchemy relationship for 'messages'
    messages: List["Message"] = Relationship(
        back_populates="chat",
        sa_relationship=sa_orm.relationship("Message", back_populates="chat")
    )


class Message(SQLModel, table=True):
    __tablename__ = "messages"

    id: uuid.UUID = Field(
        default_factory=uuid.uuid4,
        sa_column=Column(pg.UUID(as_uuid=True), primary_key=True, nullable=False),
    )
    chat_id: uuid.UUID = Field(foreign_key="chats.id", nullable=False, index=True)
    sender_id: uuid.UUID = Field(foreign_key="users.id", nullable=False, index=True)
    content: str = Field(nullable=False)
    created_at: datetime = Field(
        default_factory=lambda: datetime.now(timezone.utc),
        sa_column=Column(DateTime(timezone=True), nullable=False))

    chat: "Chat" = Relationship(
        back_populates="messages",
        sa_relationship=sa_orm.relationship("Chat", back_populates="messages")
    )
