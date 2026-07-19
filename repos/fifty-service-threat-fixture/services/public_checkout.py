"""public-checkout: internet-facing order checkout service."""
from fastapi import APIRouter

SERVICE_NAME = "public-checkout"
EXPOSURE = "external"
router = APIRouter(prefix="/public/checkout", tags=[SERVICE_NAME])


@router.post("/orders")
def create_order(cart_id: str) -> dict[str, str]:
    return {"service": SERVICE_NAME, "exposure": EXPOSURE, "cart": cart_id}
