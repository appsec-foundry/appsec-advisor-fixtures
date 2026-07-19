"""public-webhook-receiver: internet-facing endpoint accepting partner webhook callbacks."""
from fastapi import APIRouter

SERVICE_NAME = "public-webhook-receiver"
EXPOSURE = "external"
router = APIRouter(prefix="/public/webhooks", tags=[SERVICE_NAME])


@router.post("/events")
def receive(event_type: str = "ping") -> dict[str, str]:
    return {"service": SERVICE_NAME, "exposure": EXPOSURE, "event": event_type}
