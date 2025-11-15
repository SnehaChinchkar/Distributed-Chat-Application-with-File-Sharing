from fastapi import FastAPI
from app.core.db import init_db
from app.api.v1 import users, messages, files
from app.api import websocket
import uvicorn

app = FastAPI(title="Chat App (FastAPI + MongoDB Atlas + WebSocket)")

@app.on_event("startup")
async def startup():
    await init_db()

app.include_router(users.router, prefix="/api/v1/users", tags=["Users"])
app.include_router(messages.router, prefix="/api/v1/messages", tags=["Messages"])
app.include_router(files.router, prefix="/api/v1/files", tags=["Files"])

app.add_api_websocket_route("/ws", websocket.websocket_endpoint)

if __name__ == "__main__":
    uvicorn.run("app.main:app", host="0.0.0.0", port=8000, reload=True)
