"""public-media-stream: internet-facing realtime media streaming service."""
from fastapi import APIRouter

SERVICE_NAME = "public-media-stream"
EXPOSURE = "external"
router = APIRouter(prefix="/public/media", tags=[SERVICE_NAME])


@router.get("/live/{channel}")
def live(channel: str) -> dict[str, str]:
    return {"service": SERVICE_NAME, "exposure": EXPOSURE, "channel": channel}
