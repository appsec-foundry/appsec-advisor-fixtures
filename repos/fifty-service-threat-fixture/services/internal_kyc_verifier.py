"""internal-kyc-verifier: cluster-internal identity verification worker, no ingress route."""
from fastapi import APIRouter

SERVICE_NAME = "internal-kyc-verifier"
EXPOSURE = "internal"
router = APIRouter(prefix="/internal/kyc", tags=[SERVICE_NAME])


@router.post("/verify")
def verify(subject: str = "alice") -> dict[str, str]:
    return {"service": SERVICE_NAME, "exposure": EXPOSURE, "subject": subject}
