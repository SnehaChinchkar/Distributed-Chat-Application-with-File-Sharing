from app.core.db import get_db
from app.core.ws_manager import manager


async def create_group(name: str, creator_id: str):
    """Create a new group and add the creator as the first member."""
    db = get_db()  

    await db.groups.insert_one({
        "name": name,
        "members": [creator_id]
    })

    manager.groups[name] = {creator_id}

    return {"msg": f"Group '{name}' created"}


async def join_group(name: str, user_id: str):
    """Join an existing group."""
    db = get_db()  

    group = await db.groups.find_one({"name": name})
    if not group:
        return {"error": "Group not found"}

    await db.groups.update_one(
        {"name": name},
        {"$addToSet": {"members": user_id}}
    )

    manager.groups.setdefault(name, set()).add(user_id)

    return {"msg": f"User joined group '{name}'"}
