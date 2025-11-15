from datetime import datetime
from app.core.db import get_db
from app.core.ws_manager import manager


async def handle_dm(sender_id: str, msg: dict):
    """Handle a direct message (DM) and notify the recipient."""
    db = get_db()  

    to_user = await db.users.find_one({"username": msg["to_username"]})
    if not to_user:
        return

    # Build payload
    payload = {
        "type": "dm",
        "from": msg["from"],
        "to": msg["to_username"],
        "text": msg["text"],
        "ts": datetime.utcnow().isoformat(),
    }

    # Store message in MongoDB
    result = await db.messages.insert_one(payload)

    payload["_id"] = str(result.inserted_id)

    # Send via WebSocket
    await manager.send_to_user(str(to_user["_id"]), payload)


async def handle_group_msg(sender_id: str, msg: dict):
    """Handle a group message and broadcast to all group members."""
    db = get_db()  # ✅ Safe DB accessor

    payload = {
        "type": "group",
        "group": msg["group"],
        "from": msg["from"],
        "text": msg["text"],
        "ts": datetime.utcnow().isoformat(),
    }

    # Store message in MongoDB
    await db.messages.insert_one(payload)

    await manager.broadcast_group(msg["group"], payload)


async def handle_channel_msg(sender_id: str, msg: dict):
    """Handle a channel message and broadcast to all channel members."""
    db = get_db()  

    payload = {
        "type": "channel",
        "channel": msg["channel"],
        "from": msg["from"],
        "text": msg["text"],
        "ts": datetime.utcnow().isoformat(),
    }

    await db.messages.insert_one(payload)
    await manager.broadcast_channel(msg["channel"], payload)
