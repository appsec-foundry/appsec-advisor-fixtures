"""internal-service-discovery: cluster-internal service registry, no ingress route."""
from fastapi import APIRouter

SERVICE_NAME = "internal-service-discovery"
EXPOSURE = "internal"
router = APIRouter(prefix="/internal/discovery", tags=[SERVICE_NAME])


@router.get("/lookup")
def lookup(name: str = "internal-ledger") -> dict[str, str]:
    return {"service": SERVICE_NAME, "exposure": EXPOSURE, "target": name}
