"""internal-config-registry: cluster-internal configuration registry, no ingress route."""
from fastapi import APIRouter

SERVICE_NAME = "internal-config-registry"
EXPOSURE = "internal"
router = APIRouter(prefix="/internal/config", tags=[SERVICE_NAME])


@router.get("/entries")
def entries(namespace: str = "default") -> dict[str, str]:
    return {"service": SERVICE_NAME, "exposure": EXPOSURE, "namespace": namespace}
