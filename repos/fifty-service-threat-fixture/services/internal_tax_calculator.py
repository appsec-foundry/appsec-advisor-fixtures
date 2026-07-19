"""internal-tax-calculator: cluster-internal tax computation service, no ingress route."""
from fastapi import APIRouter

SERVICE_NAME = "internal-tax-calculator"
EXPOSURE = "internal"
router = APIRouter(prefix="/internal/tax", tags=[SERVICE_NAME])


@router.get("/compute")
def compute(region: str = "eu") -> dict[str, str]:
    return {"service": SERVICE_NAME, "exposure": EXPOSURE, "region": region}
