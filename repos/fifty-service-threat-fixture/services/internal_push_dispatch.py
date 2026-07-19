"""internal-push-dispatch: cluster-internal mobile push worker, no ingress route."""
from fastapi import APIRouter

SERVICE_NAME = "internal-push-dispatch"
EXPOSURE = "internal"
router = APIRouter(prefix="/internal/push", tags=[SERVICE_NAME])


@router.post("/send")
def send(device: str = "d-1") -> dict[str, str]:
    return {"service": SERVICE_NAME, "exposure": EXPOSURE, "device": device}
