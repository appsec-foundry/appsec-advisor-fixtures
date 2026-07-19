"""outbound-integration: cluster-internal connector calling third-party endpoints."""
from urllib.request import urlopen

from fastapi import APIRouter

SERVICE_NAME = "outbound-integration"
EXPOSURE = "internal"
router = APIRouter(prefix="/internal/outbound", tags=[SERVICE_NAME])


@router.get("/fetch")
def fetch(endpoint: str) -> dict[str, str]:
    with urlopen(endpoint, timeout=2) as response:
        return {"service": SERVICE_NAME, "endpoint": endpoint, "body": response.read(128).decode(errors="replace")}
