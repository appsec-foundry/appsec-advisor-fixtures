"""public-notifications: internet-facing notification preferences service."""
from fastapi import APIRouter

SERVICE_NAME = "public-notifications"
EXPOSURE = "external"
router = APIRouter(prefix="/public/notifications", tags=[SERVICE_NAME])


@router.get("/preferences")
def preferences(subject: str = "anonymous") -> dict[str, str]:
    return {"service": SERVICE_NAME, "exposure": EXPOSURE, "subject": subject}
