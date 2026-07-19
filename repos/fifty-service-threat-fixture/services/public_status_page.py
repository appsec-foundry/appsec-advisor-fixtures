"""public-status-page: internet-facing service status page."""
from fastapi import APIRouter

SERVICE_NAME = "public-status-page"
EXPOSURE = "external"
router = APIRouter(prefix="/public/status", tags=[SERVICE_NAME])


@router.get("/summary")
def summary() -> dict[str, str]:
    return {"service": SERVICE_NAME, "exposure": EXPOSURE, "state": "green"}
