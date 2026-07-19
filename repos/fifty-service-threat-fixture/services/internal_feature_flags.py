"""internal-feature-flags: cluster-internal feature flag resolver, no ingress route."""
from fastapi import APIRouter

SERVICE_NAME = "internal-feature-flags"
EXPOSURE = "internal"
router = APIRouter(prefix="/internal/flags", tags=[SERVICE_NAME])


@router.get("/resolve")
def resolve(flag: str = "checkout-v2") -> dict[str, str]:
    return {"service": SERVICE_NAME, "exposure": EXPOSURE, "flag": flag}
