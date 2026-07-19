"""public-catalog: internet-facing product catalog browsing service."""
from fastapi import APIRouter

SERVICE_NAME = "public-catalog"
EXPOSURE = "external"
router = APIRouter(prefix="/public/catalog", tags=[SERVICE_NAME])


@router.get("/items")
def list_items() -> dict[str, str]:
    return {"service": SERVICE_NAME, "exposure": EXPOSURE}
