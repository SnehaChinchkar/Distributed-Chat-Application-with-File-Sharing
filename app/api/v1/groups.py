from fastapi import APIRouter
from app.services.group_service import create_group, join_group

router = APIRouter()

@router.post("/create")
async def create(data: dict):
    return await create_group(data["name"], data["creator_id"])

@router.post("/join")
async def join(data: dict):
    return await join_group(data["name"], data["user_id"])
