"""internal-user-directory: cluster-internal user lookup service, no ingress route."""
from fastapi import APIRouter

SERVICE_NAME = "internal-user-directory"
EXPOSURE = "internal"
router = APIRouter(prefix="/internal/directory", tags=[SERVICE_NAME])


@router.get("/users/{subject}")
def lookup(subject: str) -> dict[str, str]:
    return {"service": SERVICE_NAME, "exposure": EXPOSURE, "subject": subject}
