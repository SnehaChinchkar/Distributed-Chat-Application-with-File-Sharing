from fastapi import APIRouter, Depends
from app.core.db import get_db

router = APIRouter()


@router.get("/history/{username}")
async def get_history(username: str, db=Depends(get_db)):  # ✅ Use DB dependency
    # Fetch all messages sent or received by this user
    msgs = await db.messages.find(
        {"$or": [{"from": username}, {"to": username}]}
    ).to_list(None)

    return {"messages": msgs}
