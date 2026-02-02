from typing import Optional, List
from datetime import datetime
from pydantic import BaseModel
from enum import Enum

class OrderStatus(str, Enum):
    PENDING = "PENDING"
    ACCEPTED = "ACCEPTED"
    PICKED_UP = "PICKED_UP"
    DELIVERED = "DELIVERED"
    CANCELED = "CANCELED"

class Location(BaseModel):
    lat: float
    lng: float
    address: Optional[str] = None

# Shared properties
class OrderBase(BaseModel):
    pickup_address: Optional[str] = None
    dropoff_address: Optional[str] = None
    price: Optional[float] = None
    distance_km: Optional[float] = None

# Properties to receive via API on creation
class OrderCreate(OrderBase):
    pickup_lat: float
    pickup_lng: float
    dropoff_lat: float
    dropoff_lng: float
    pickup_address: str
    dropoff_address: str

# Properties to receive via API on update
class OrderUpdate(OrderBase):
    status: Optional[OrderStatus] = None
    driver_id: Optional[int] = None

class OrderInDBBase(OrderBase):
    id: int
    user_id: int
    driver_id: Optional[int] = None
    status: OrderStatus
    created_at: datetime
    
    class Config:
        from_attributes = True

# Additional properties to return via API
class Order(OrderInDBBase):
    pickup_location: Optional[Location] = None
    dropoff_location: Optional[Location] = None

    class Config:
        from_attributes = True
