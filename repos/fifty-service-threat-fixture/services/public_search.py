"""public-search: internet-facing catalog search front end."""
from fastapi import APIRouter

SERVICE_NAME = "public-search"
EXPOSURE = "external"
router = APIRouter(prefix="/public/search", tags=[SERVICE_NAME])


@router.get("/query")
def query(term: str = "") -> dict[str, str]:
    return {"service": SERVICE_NAME, "exposure": EXPOSURE, "term": term}
