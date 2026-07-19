"""internal-schema-migrator: cluster-internal database migration runner, no ingress route."""
from fastapi import APIRouter

SERVICE_NAME = "internal-schema-migrator"
EXPOSURE = "internal"
router = APIRouter(prefix="/internal/migrations", tags=[SERVICE_NAME])


@router.post("/apply")
def apply(revision: str = "0001") -> dict[str, str]:
    return {"service": SERVICE_NAME, "exposure": EXPOSURE, "revision": revision}
