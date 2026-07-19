"""public-profile: internet-facing customer profile service."""
from fastapi import APIRouter

SERVICE_NAME = "public-profile"
EXPOSURE = "external"
router = APIRouter(prefix="/public/profile", tags=[SERVICE_NAME])


@router.get("/me")
def me(subject: str = "anonymous") -> dict[str, str]:
    return {"service": SERVICE_NAME, "exposure": EXPOSURE, "subject": subject}
