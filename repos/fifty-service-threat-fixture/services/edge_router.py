"""edge-router: internet-facing request router in front of the public services."""
from fastapi import APIRouter

SERVICE_NAME = "edge-router"
EXPOSURE = "external"
router = APIRouter(prefix="/public/edge", tags=[SERVICE_NAME])


@router.get("/resolve")
def resolve(target: str = "public-catalog") -> dict[str, str]:
    return {"service": SERVICE_NAME, "exposure": EXPOSURE, "target": target}
