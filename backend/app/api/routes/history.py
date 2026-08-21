from fastapi import APIRouter, Depends

from app.core import database
from app.core.security import get_current_user
from app.schemas.schemas import DashboardResponse

router = APIRouter(prefix="/api", tags=["history"])


@router.get("/dashboard", response_model=DashboardResponse)
async def dashboard(current_user: dict = Depends(get_current_user)):
    user_id = current_user["id"]
    stats = database.get_dashboard_stats(user_id)
    activity = database.get_recent_activity(user_id)
    breakdown = database.get_category_breakdown(user_id)
    timeline = database.get_activity_timeline(user_id)
    return DashboardResponse(
        **stats, recent_activity=activity, category_breakdown=breakdown, activity_timeline=timeline
    )


@router.get("/history/repositories")
async def repository_history(current_user: dict = Depends(get_current_user)):
    return database.get_repo_history(current_user["id"])


@router.get("/history/predictions")
async def prediction_history(current_user: dict = Depends(get_current_user)):
    return database.get_prediction_history(current_user["id"])
