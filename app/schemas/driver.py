from typing import Optional
from pydantic import BaseModel, EmailStr

# Shared properties
class DriverBase(BaseModel):
    email: Optional[EmailStr] = None
    phone: str
    full_name: Optional[str] = None
    national_id_card_url: Optional[str] = None
    
    is_active: Optional[bool] = True
    is_approved: Optional[bool] = False
    is_online: Optional[bool] = False

# Properties to receive via API on creation
class DriverCreate(DriverBase):
    password: str

# Properties to receive via API on update
class DriverUpdate(DriverBase):
    password: Optional[str] = None
    current_lat: Optional[float] = None
    current_lng: Optional[float] = None

class DriverInDBBase(DriverBase):
    id: Optional[int] = None
    
    class Config:
        from_attributes = True

# Additional properties to return via API
class Driver(DriverInDBBase):
    pass

class DriverInDB(DriverInDBBase):
    hashed_password: str
