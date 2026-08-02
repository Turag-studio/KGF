from fastapi import APIRouter

from app.api.v1 import auth, dashboard, internal, inventory, orders

api_router = APIRouter(prefix="/api/v1")
api_router.include_router(auth.router)
api_router.include_router(orders.router)
api_router.include_router(inventory.router)
api_router.include_router(dashboard.router)
api_router.include_router(internal.router)
