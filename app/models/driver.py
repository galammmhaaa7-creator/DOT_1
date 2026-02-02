from sqlalchemy import Boolean, Column, Integer, String, Float, DateTime
from sqlalchemy.sql import func
from geoalchemy2 import Geometry
from app.db.base import Base

class Driver(Base):
    id = Column(Integer, primary_key=True, index=True)
    full_name = Column(String, index=True)
    email = Column(String, unique=True, index=True, nullable=True)
    phone = Column(String, unique=True, index=True, nullable=False)
    hashed_password = Column(String, nullable=False)
    national_id_card_url = Column(String, nullable=True)
    
    is_active = Column(Boolean(), default=True) # Can login
    is_approved = Column(Boolean(), default=False) # Admin approved
    is_online = Column(Boolean(), default=False) # Currently working
    
    # Location (PostGIS)
    # Using Geometry('POINT', srid=4326) for GPS coordinates
    current_location = Column(Geometry('POINT', srid=4326), nullable=True)
    
    created_at = Column(DateTime(timezone=True), server_default=func.now())
