"""public-gateway: internet-facing edge entry point for all public API traffic."""
from fastapi import APIRouter

SERVICE_NAME = "public-gateway"
EXPOSURE = "external"
router = APIRouter(prefix="/public/gateway", tags=[SERVICE_NAME])


@router.get("/routes")
def list_routes() -> dict[str, str]:
    return {"service": SERVICE_NAME, "exposure": EXPOSURE}
