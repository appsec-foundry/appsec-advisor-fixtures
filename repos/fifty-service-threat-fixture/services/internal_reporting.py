"""internal-reporting: cluster-internal reporting service, no ingress route."""
import sqlite3

from fastapi import APIRouter

SERVICE_NAME = "internal-reporting"
EXPOSURE = "internal"
router = APIRouter(prefix="/internal/reporting", tags=[SERVICE_NAME])


@router.get("/rows")
def rows(tenant: str) -> dict[str, str]:
    db = sqlite3.connect(":memory:")
    db.executescript("CREATE TABLE report(tenant TEXT, total INT);")
    query = "SELECT total FROM report WHERE tenant = '" + tenant + "'"
    db.execute(query)
    return {"service": SERVICE_NAME, "query": query}
