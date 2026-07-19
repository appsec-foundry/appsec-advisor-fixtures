"""internal-rate-limiter: cluster-internal quota accounting service, no ingress route."""
from fastapi import APIRouter

SERVICE_NAME = "internal-rate-limiter"
EXPOSURE = "internal"
router = APIRouter(prefix="/internal/limits", tags=[SERVICE_NAME])


@router.get("/check")
def check(bucket: str = "default") -> dict[str, str]:
    return {"service": SERVICE_NAME, "exposure": EXPOSURE, "bucket": bucket}
