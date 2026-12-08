from fastapi import APIRouter

from app.api.v1.endpoints.analytics import router as analytics_router
from app.api.v1.endpoints.budgets import router as budgets_router
from app.api.v1.endpoints.categories import router as categories_router
from app.api.v1.endpoints.dashboard import router as dashboard_router
from app.api.v1.endpoints.demo import router as demo_router
from app.api.v1.endpoints.profile import router as profile_router
from app.api.v1.endpoints.transactions import router as transactions_router
from app.api.v1.endpoints.auth import router as auth_router
from app.api.v1.endpoints.goals import router as goals_router
from app.api.v1.endpoints.health import router as health_router
from app.api.v1.endpoints.notifications import router as notifications_router
from app.api.v1.endpoints.preferences import router as preferences_router
  
router = APIRouter()
router.include_router(analytics_router)
router.include_router(budgets_router)
router.include_router(categories_router)
router.include_router(dashboard_router)
router.include_router(demo_router)
router.include_router(profile_router)
router.include_router(transactions_router)
router.include_router(auth_router)
router.include_router(goals_router)
router.include_router(health_router)
router.include_router(notifications_router)
router.include_router(preferences_router)