"""internal-inventory: cluster-internal stock level service, no ingress route."""
from fastapi import APIRouter

SERVICE_NAME = "internal-inventory"
EXPOSURE = "internal"
router = APIRouter(prefix="/internal/inventory", tags=[SERVICE_NAME])


@router.get("/levels")
def levels(sku: str = "sku-1") -> dict[str, str]:
    return {"service": SERVICE_NAME, "exposure": EXPOSURE, "sku": sku}
