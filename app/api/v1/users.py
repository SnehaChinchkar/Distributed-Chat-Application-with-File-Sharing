from fastapi import APIRouter, HTTPException
from app.services.user_service import register_user, login_user

router = APIRouter()

@router.post("/register")
async def register(data: dict):
    return await register_user(data)

@router.post("/login")
async def login(data: dict):
    return await login_user(data)
