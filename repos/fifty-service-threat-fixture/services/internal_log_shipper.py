"""internal-log-shipper: cluster-internal log forwarding daemon, no ingress route."""
from fastapi import APIRouter

SERVICE_NAME = "internal-log-shipper"
EXPOSURE = "internal"
router = APIRouter(prefix="/internal/logs", tags=[SERVICE_NAME])


@router.post("/ship")
def ship(stream: str = "app") -> dict[str, str]:
    return {"service": SERVICE_NAME, "exposure": EXPOSURE, "stream": stream}
