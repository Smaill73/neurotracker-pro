from .common import router as common_router
from .daily import router as daily_router
from .report import router as report_router

routers = [
    common_router,
    daily_router,
    report_router
]
