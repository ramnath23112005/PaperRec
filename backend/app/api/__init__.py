from app.api.auth import router as auth_router
from app.api.papers import router as papers_router
from app.api.recommendations import router as recommendations_router
from app.api.search import router as search_router
from app.api.analytics import router as analytics_router
from app.api.users import router as users_router
from app.api.imports import router as imports_router

routers = [
    auth_router,
    papers_router,
    recommendations_router,
    search_router,
    analytics_router,
    users_router,
    imports_router,
]
