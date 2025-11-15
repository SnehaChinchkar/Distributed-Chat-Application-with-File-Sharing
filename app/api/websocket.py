from fastapi import WebSocket, WebSocketDisconnect, Query
from app.core.auth import decode_token
from app.core.ws_manager import manager
from app.services.message_service import handle_dm, handle_group_msg, handle_channel_msg

async def websocket_endpoint(ws: WebSocket, token: str = Query(...)):

    data = decode_token(token)
    user_id, username = data["sub"], data["username"]

    await manager.connect(user_id, ws, username)
    print(f"[SUCCESS] {username} connected")

    try:
        while True:
            msg = await ws.receive_json()
            msg_type = msg.get("type")

            if msg_type == "dm":
                await handle_dm(user_id, msg)
            elif msg_type == "group":
                await handle_group_msg(user_id, msg)
            elif msg_type == "channel":
                await handle_channel_msg(user_id, msg)
    except WebSocketDisconnect:
        manager.disconnect(user_id, ws)
        print(f"[DISCONNECTED] {username} ")

        await manager.broadcast_online_users()
    except Exception as e:
        manager.disconnect(user_id, ws)
        print(f"[ERROR] {username} disconnected with error: {e}")
        await manager.broadcast_online_users()
