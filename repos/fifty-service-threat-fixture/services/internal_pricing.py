"""internal-pricing: cluster-internal price resolution service, no ingress route."""
from fastapi import APIRouter

SERVICE_NAME = "internal-pricing"
EXPOSURE = "internal"
router = APIRouter(prefix="/internal/pricing", tags=[SERVICE_NAME])


@router.get("/resolve")
def resolve(sku: str = "sku-1") -> dict[str, str]:
    return {"service": SERVICE_NAME, "exposure": EXPOSURE, "sku": sku}
