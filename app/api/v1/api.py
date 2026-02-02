from fastapi import APIRouter
from app.api.v1.endpoints import auth, orders, drivers

api_router = APIRouter()
api_router.include_router(auth.router, tags=["login"])
api_router.include_router(orders.router, prefix="/orders", tags=["orders"])
api_router.include_router(drivers.router, prefix="/drivers", tags=["drivers"])
