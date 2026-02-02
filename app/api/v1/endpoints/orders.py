from typing import Any, List
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from geoalchemy2.shape import to_shape, from_shape
from shapely.geometry import Point

from app.api import deps
from app.models.order import Order, OrderStatus
from app.models.user import User
from app.schemas.order import OrderCreate, Order as OrderSchema

router = APIRouter()

@router.post("/", response_model=OrderSchema)
def create_order(
    *,
    db: Session = Depends(deps.get_db),
    order_in: OrderCreate,
    current_user: User = Depends(deps.get_current_user),
) -> Any:
    """
    Create new order.
    """
    # Create Geometry points
    # Note: ST_Point(lon, lat) -> x=lon, y=lat
    # GeoAlchemy2 expects WKT or WKB or specific format. 
    # Or we can use 'POINT(lng lat)' string.
    
    pickup_wkt = f"POINT({order_in.pickup_lng} {order_in.pickup_lat})"
    dropoff_wkt = f"POINT({order_in.dropoff_lng} {order_in.dropoff_lat})"
    
    # Calculate price (simple mocked logic for now, google maps API later)
    # price = calculate_price(...)
    price = 1000.0 # Default base price
    
    order = Order(
        user_id=current_user.id,
        pickup_location=pickup_wkt,
        dropoff_location=dropoff_wkt,
        pickup_address=order_in.pickup_address,
        dropoff_address=order_in.dropoff_address,
        status=OrderStatus.PENDING,
        price=price,
        distance_km=0.0 # Calculate this later
    )
    db.add(order)
    db.commit()
    db.refresh(order)
    return order

@router.get("/", response_model=List[OrderSchema])
def read_orders(
    db: Session = Depends(deps.get_db),
    current_user: User = Depends(deps.get_current_user),
    skip: int = 0,
    limit: int = 100,
) -> Any:
    """
    Retrieve orders for current user.
    """
    orders = db.query(Order).filter(Order.user_id == current_user.id).offset(skip).limit(limit).all()
    # Need to convert Geometry to schemas if not handled automatically
    return orders
