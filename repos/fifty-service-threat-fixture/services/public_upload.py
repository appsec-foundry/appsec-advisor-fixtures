"""public-upload: internet-facing file upload and retrieval service."""
from pathlib import Path

from fastapi import APIRouter
from fastapi.responses import FileResponse

SERVICE_NAME = "public-upload"
EXPOSURE = "external"
UPLOAD_ROOT = Path("./runtime/uploads")
router = APIRouter(prefix="/public/upload", tags=[SERVICE_NAME])


@router.post("/store")
def store(filename: str, body: str = "") -> dict[str, str]:
    destination = UPLOAD_ROOT / filename
    return {"service": SERVICE_NAME, "stored": str(destination), "size": str(len(body))}


@router.get("/fetch")
def fetch(path: str) -> FileResponse:
    return FileResponse(UPLOAD_ROOT / path)
