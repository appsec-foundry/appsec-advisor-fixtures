"""internal-sms-dispatch: cluster-internal SMS sending worker, no ingress route."""
from fastapi import APIRouter

SERVICE_NAME = "internal-sms-dispatch"
EXPOSURE = "internal"
router = APIRouter(prefix="/internal/sms", tags=[SERVICE_NAME])


@router.post("/send")
def send(number: str = "+10000000000") -> dict[str, str]:
    return {"service": SERVICE_NAME, "exposure": EXPOSURE, "number": number}
