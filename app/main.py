from fastapi import FastAPI

from app.database import init_db
from .routers import auth_routes,chat_ws

app=FastAPI()

app.include_router(auth_routes.router,prefix="/auth",tags=["auth"])
app.include_router(auth_routes.chat_ws,tags=["chat websocket"])

@app.on_event("startup")
async def startup():
    await init_db()