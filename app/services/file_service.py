import os
import uuid
import shutil
from datetime import datetime
from app.core.db import get_db
from app.config import settings


async def save_file(file, target_type: str, target: str):
    """Save uploaded file to disk and store metadata in MongoDB."""
    db = get_db() 
    os.makedirs(settings.FILE_DIR, exist_ok=True)


    unique_name = f"{uuid.uuid4().hex}_{file.filename}"
    path = os.path.join(settings.FILE_DIR, unique_name)

    with open(path, "wb") as f:
        shutil.copyfileobj(file.file, f)

    doc = {
        "filename": file.filename,
        "stored_path": path,
        "target_type": target_type,
        "target": target,
        "created_at": datetime.utcnow(),
    }

    await db.files.insert_one(doc)

    return {"msg": "File saved", "filename": file.filename}
