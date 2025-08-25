from fastapi import WebSocket
from typing import Dict,List
import uuid

class ConnectionManager():

    def __init__(self) :
        self.active_connections: Dict[uuid.UUID, List[WebSocket]] = {}

    async def connect(self,chat_id:uuid.UUID,websocket:WebSocket):
        await websocket.accept()
        if chat_id not in self.active_connections:
            self.active_connections[chat_id]=[]
        self.active_connections[chat_id].append(websocket)

    async def disconnect(self,chat_id:uuid.UUID,websocket:WebSocket):
        if chat_id in self.active_connections:
            self.active_connections[chat_id].remove(websocket)
            if not self.active_connections[chat_id]:
                del self.active_connections[chat_id]

    async def broadcast(self,chat_id:uuid.UUID,msg:dict):
        if chat_id in self.active_connections:
            for connection in self.active_connections[chat_id]:
                await connection.send_json(msg)

manager=ConnectionManager()       
    