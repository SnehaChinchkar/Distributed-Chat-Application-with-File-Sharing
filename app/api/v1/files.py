import os
import uuid
import shutil
from datetime import datetime
from pathlib import Path
from bson import ObjectId
from fastapi import APIRouter, UploadFile, File, Form, Depends
from fastapi.responses import FileResponse

from app.core.db import get_db
from app.config import settings
from app.core.ws_manager import manager  # ✅ for websocket notifications

router = APIRouter()


# ---------- UPLOAD ----------
@router.post("/upload")
async def upload_file(
    target_type: str = Form(...),
    target: str = Form(...),
    file: UploadFile = File(...),
    db=Depends(get_db),   # ✅ Use DB dependency
):
    # Ensure the upload directory exists
    upload_dir = Path(settings.FILE_DIR)
    upload_dir.mkdir(parents=True, exist_ok=True)

    # Generate unique filename
    unique_name = f"{uuid.uuid4().hex}_{file.filename}"
    dest = upload_dir / unique_name

    # Save file to disk
    with dest.open("wb") as f:
        shutil.copyfileobj(file.file, f)

    # Insert file metadata into DB
    doc = {
        "filename": file.filename,
        "stored_path": str(dest),
        "target_type": target_type,
        "target": target,
        "created_at": datetime.utcnow(),
    }
    res = await db.files.insert_one(doc)

    # Build WebSocket notification payload
    payload = {
        "type": "file",
        "file_id": str(res.inserted_id),
        "filename": file.filename,
        "target": target,
        "target_type": target_type,
    }

    # ✅ Notify target user if it's a DM
    if target_type == "dm":
        to_user = await db.users.find_one({"username": target})
        if to_user:
            await manager.send_to_user(str(to_user["_id"]), payload)

    # (Optional: extend for group/channel file notifications later)

    return {
        "file_id": str(res.inserted_id),
        "filename": file.filename
    }


# ---------- DOWNLOAD ----------
@router.get("/download/{file_id}")
async def download_file(file_id: str, db=Depends(get_db)):  # ✅ Use DB dependency
    # Lookup file in MongoDB
    doc = await db.files.find_one({"_id": ObjectId(file_id)})
    if not doc:
        return {"error": "File not found"}

    # Ensure file still exists on disk
    if not os.path.exists(doc["stored_path"]):
        return {"error": "File missing on server"}

    # Send file as attachment
    return FileResponse(
        path=doc["stored_path"],
        filename=doc["filename"],
        media_type="application/octet-stream",
    )
