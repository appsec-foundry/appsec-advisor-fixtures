"""internal-cache-warmer: cluster-internal cron job priming caches, no ingress route."""
from fastapi import APIRouter

SERVICE_NAME = "internal-cache-warmer"
EXPOSURE = "internal"
router = APIRouter(prefix="/internal/cache", tags=[SERVICE_NAME])


@router.post("/warm")
def warm(region: str = "eu") -> dict[str, str]:
    return {"service": SERVICE_NAME, "exposure": EXPOSURE, "region": region}
