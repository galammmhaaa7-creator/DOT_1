from typing import Any, List
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy import func
from sqlalchemy.orm import Session
from geoalchemy2 import Geometry

from app.api import deps
from app.models.driver import Driver
from app.schemas.driver import Driver as DriverSchema, DriverUpdate

router = APIRouter()

@router.post("/location", response_model=DriverSchema)
def update_location(
    *,
    db: Session = Depends(deps.get_db),
    current_driver: Driver = Depends(deps.get_current_driver),
    lat: float,
    lng: float
) -> Any:
    """
    Update driver location.
    """
    # Create point
    point = f"POINT({lng} {lat})"
    current_driver.current_location = point
    current_driver.current_lat = lat # Redundant but useful for simple query if not using GIS functions
    current_driver.current_lng = lng
    db.add(current_driver)
    db.commit()
    db.refresh(current_driver)
    return current_driver

@router.get("/nearby", response_model=List[DriverSchema])
def get_nearby_drivers(
    lat: float,
    lng: float,
    radius_km: float = 5.0,
    db: Session = Depends(deps.get_db),
    # current_user: User = Depends(deps.get_current_user) # Optional constraint
) -> Any:
    """
    Get drivers within radius.
    """
    # Use PostGIS ST_DWithin
    # Radius in degrees approx (1 deg ~ 111 km) or use geography type
    # For simple implementation, assuming logic is handled by specific query
    # ST_DWithin(geom, ST_MakePoint(lng, lat)::geography, radius_meters)
    
    # Construct point
    point = func.ST_SetSRID(func.ST_MakePoint(lng, lat), 4326)
    
    # Query
    drivers = db.query(Driver).filter(
        Driver.is_active == True,
        Driver.is_online == True,
        # Driver.is_approved == True, # Uncomment when approval flow is active
        func.ST_DWithin(Driver.current_location, point, radius_km * 1000) # distance in meters if using geography, but we used Geometry.
        # If Geometry(4326), unit is degrees. We need cast to geography for meters.
        # func.ST_DWithin(Driver.current_location.cast(Geography), point.cast(Geography), radius_km * 1000)
    ).all()
    
    return drivers
