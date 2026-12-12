from fastapi import APIRouter

router = APIRouter()


@router.get("/")
async def api_root() -> dict[str, str]:
    """Placeholder root endpoint for API v1."""
    return {"message": "STRATOS API v1"}
