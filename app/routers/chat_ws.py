from fastapi import APIRouter, WebSocket, Depends,HTTPException
from sqlmodel import select
from sqlalchemy.exc import SQLAlchemyError
from sqlalchemy.ext.asyncio import AsyncSession
from app.models import Chat, Message
from app.database import get_session
from app.websockets import manager
import uuid
from ..auth import get_current_user,get_user_from_token
router = APIRouter()

@router.websocket("/ws/{chat_id}/{user_id}")
async def websocket_endpoint(
    websocket: WebSocket,
    chat_id: uuid.UUID,
    user_id: uuid.UUID,
    session:AsyncSession=Depends(get_session)  # inject async DB session
):
    # Verify that the user belongs to the chat
    auth_header = websocket.headers.get("authorization")
    if not auth_header or not auth_header.startswith("Bearer "):
        await websocket.close(code=1008)
        return
    token=auth_header.split(" ")[1]

    result = await session.execute(select(Chat).where(Chat.id == chat_id))
    chat = result.scalar_one_or_none()
    sender=await get_user_from_token(token,session)
    if chat.user1_id==user_id:
        user1=user_id
        user2=sender.id
    else:
        user1=sender.id
        user2=user_id

    if not chat:
        await websocket.close(code=4001)  # unauthorized
        return
    await manager.connect(chat_id, websocket)

    try:
        while True:
            data = await websocket.receive_json()
            content = data.get("content")
            # Save message in DB (async)
            try:
                message = Message(chat_id=chat_id, sender_id=user1, content=content)
                session.add(message)
                await session.commit()
                await session.refresh(message)

                # Broadcast message to all clients in this chat
                await manager.broadcast(chat_id, {
                    "id": str(message.id),
                    "chat_id": str(chat_id),
                    "sender_id": str(user_id),
                    "content": message.content,
                    "created_at": message.created_at.isoformat()
                })

            except SQLAlchemyError as e:
                await websocket.send_json({"error": "DB error", "details": str(e)})
                await session.rollback()

    except Exception:
        print("something is wrong")
    finally:
        manager.disconnect(chat_id, websocket)
