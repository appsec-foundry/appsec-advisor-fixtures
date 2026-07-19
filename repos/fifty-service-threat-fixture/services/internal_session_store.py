"""internal-session-store: cluster-internal session state store, no ingress route."""
from fastapi import APIRouter

SERVICE_NAME = "internal-session-store"
EXPOSURE = "internal"
router = APIRouter(prefix="/internal/sessions", tags=[SERVICE_NAME])


@router.get("/{session_id}")
def read_session(session_id: str) -> dict[str, str]:
    return {"service": SERVICE_NAME, "exposure": EXPOSURE, "session": session_id}
