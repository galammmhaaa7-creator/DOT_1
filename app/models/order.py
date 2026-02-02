from sqlalchemy import Column, Integer, String, Float, DateTime, ForeignKey, Enum
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
from geoalchemy2 import Geometry
import enum
from app.db.base import Base

class OrderStatus(str, enum.Enum):
    PENDING = "PENDING"
    ACCEPTED = "ACCEPTED"
    PICKED_UP = "PICKED_UP"
    DELIVERED = "DELIVERED"
    CANCELED = "CANCELED"

class Order(Base):
    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("user.id"), nullable=False)
    driver_id = Column(Integer, ForeignKey("driver.id"), nullable=True)
    
    # Locations
    pickup_location = Column(Geometry('POINT', srid=4326), nullable=False)
    dropoff_location = Column(Geometry('POINT', srid=4326), nullable=False)
    pickup_address = Column(String, nullable=True)
    dropoff_address = Column(String, nullable=True)
    
    status = Column(String, default=OrderStatus.PENDING)
    price = Column(Float, nullable=True)
    distance_km = Column(Float, nullable=True)
    
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())
    
    # Relationships (Optional, need to be defined in User/Driver too if used)
    # user = relationship("User", back_populates="orders")
    # driver = relationship("Driver", back_populates="orders")
