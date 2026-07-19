"""internal-email-dispatch: cluster-internal email sending worker, no ingress route."""
from fastapi import APIRouter

SERVICE_NAME = "internal-email-dispatch"
EXPOSURE = "internal"
router = APIRouter(prefix="/internal/email", tags=[SERVICE_NAME])


@router.post("/send")
def send(template: str = "welcome") -> dict[str, str]:
    return {"service": SERVICE_NAME, "exposure": EXPOSURE, "template": template}
