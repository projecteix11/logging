from fastapi import APIRouter, Depends

from app.core.auth import verify_supabase_jwt
from app.modules.metrics.service import get_summary

router = APIRouter(
    prefix="/api/v1/metrics",
    tags=["metrics"],
    dependencies=[Depends(verify_supabase_jwt)],
)


@router.get("/summary")
async def metrics_summary() -> dict:
    """Real-time metrics summary for the last 24 hours."""
    return await get_summary()
