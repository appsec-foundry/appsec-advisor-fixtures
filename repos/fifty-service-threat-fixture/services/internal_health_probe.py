"""internal-health-probe: cluster-internal liveness probe aggregator, no ingress route."""
from fastapi import APIRouter

SERVICE_NAME = "internal-health-probe"
EXPOSURE = "internal"
router = APIRouter(prefix="/internal/health", tags=[SERVICE_NAME])


@router.get("/check")
def check(target: str = "internal-ledger") -> dict[str, str]:
    return {"service": SERVICE_NAME, "exposure": EXPOSURE, "target": target}
