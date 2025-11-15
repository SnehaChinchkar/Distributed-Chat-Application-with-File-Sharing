from fastapi import HTTPException
from app.core.db import get_db
from app.core.auth import hash_password, verify_password, create_token


async def register_user(data: dict):
    """Register a new user in the database."""
    db = get_db() 

    if await db.users.find_one({"username": data["username"]}):
        raise HTTPException(status_code=400, detail="Username already exists")

    # Hash password
    data["password"] = hash_password(data["password"])

    # Insert user into DB
    res = await db.users.insert_one(data)

    return {"msg": "Registered", "id": str(res.inserted_id)}


async def login_user(data: dict):
    """Authenticate user and return a JWT token."""
    db = get_db()  

    user = await db.users.find_one({"username": data["username"]})
    if not user or not verify_password(data["password"], user["password"]):
        raise HTTPException(status_code=401, detail="Invalid credentials")

    token = create_token(user["_id"], user["username"])
    return {"access_token": token}
