"""internal-sanctions-screen: cluster-internal sanctions list screening worker, no ingress route."""
from fastapi import APIRouter

SERVICE_NAME = "internal-sanctions-screen"
EXPOSURE = "internal"
router = APIRouter(prefix="/internal/sanctions", tags=[SERVICE_NAME])


@router.post("/screen")
def screen(subject: str = "alice") -> dict[str, str]:
    return {"service": SERVICE_NAME, "exposure": EXPOSURE, "subject": subject}
