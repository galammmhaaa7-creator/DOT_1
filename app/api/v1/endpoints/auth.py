from datetime import timedelta
from typing import Any
from fastapi import APIRouter, Depends, HTTPException, status
from fastapi.security import OAuth2PasswordRequestForm
from sqlalchemy.orm import Session

from app.api import deps
from app.core import security
from app.core.config import settings
from app.models.user import User
from app.models.driver import Driver
from app.schemas.token import Token
from app.schemas.user import UserCreate, User as UserSchema
from app.schemas.driver import DriverCreate, Driver as DriverSchema

router = APIRouter()

@router.post("/login/access-token", response_model=Token)
def login_access_token(
    db: Session = Depends(deps.get_db),
    form_data: OAuth2PasswordRequestForm = Depends()
) -> Any:
    """
    OAuth2 compatible token login, get an access token for future requests
    """
    # 1. Check Admin
    if form_data.username == "admin" and form_data.password == "123123782005":
        access_token_expires = timedelta(minutes=settings.ACCESS_TOKEN_EXPIRE_MINUTES)
        return {
            "access_token": security.create_access_token(
                subject="admin", expires_delta=access_token_expires
            ),
            "token_type": "bearer",
        }

    # 2. Check User (using phone or email)
    user = db.query(User).filter(
        (User.email == form_data.username) | (User.phone == form_data.username)
    ).first()
    
    if user:
        if not security.verify_password(form_data.password, user.hashed_password):
             raise HTTPException(status_code=400, detail="Incorrect email/phone or password")
        if not user.is_active:
             raise HTTPException(status_code=400, detail="Inactive user")
        
        access_token_expires = timedelta(minutes=settings.ACCESS_TOKEN_EXPIRE_MINUTES)
        return {
            "access_token": security.create_access_token(
                subject=f"user:{user.id}", expires_delta=access_token_expires
            ),
            "token_type": "bearer",
        }
    
    # 3. Check Driver
    driver = db.query(Driver).filter(
        (Driver.email == form_data.username) | (Driver.phone == form_data.username)
    ).first()
    
    if driver:
        if not security.verify_password(form_data.password, driver.hashed_password):
             raise HTTPException(status_code=400, detail="Incorrect email/phone or password")
        if not driver.is_active:
             raise HTTPException(status_code=400, detail="Inactive driver")
        
        # We might want to distinguish driver token from user token
        # For now, using same structure, but subject is 'driver:{id}'?
        # Or just ID. If ID conflicts, we have a problem.
        # Ideally subject should clearly indicate type.
        # But for 'deps.get_current_user', it expects user ID.
        # We should update deps to handle this.
        # For now, let's prefix subject? 
        # But 'get_current_user' uses int(token_data.sub).
        # We need a better strategy. 
        # Let's assume for now Driver App uses a different endpoint or we handle it in deps.
        # Let's use string subject: "user:1", "driver:5".
        
        access_token_expires = timedelta(minutes=settings.ACCESS_TOKEN_EXPIRE_MINUTES)
        return {
            "access_token": security.create_access_token(
                subject=f"driver:{driver.id}", expires_delta=access_token_expires
            ),
            "token_type": "bearer",
        }

    raise HTTPException(status_code=400, detail="Incorrect email/phone or password")

@router.post("/register", response_model=UserSchema)
def register_user(
    *,
    db: Session = Depends(deps.get_db),
    user_in: UserCreate,
) -> Any:
    """
    Create new user.
    """
    user = db.query(User).filter(User.phone == user_in.phone).first()
    if user:
        raise HTTPException(
            status_code=400,
            detail="The user with this phone already exists in the system.",
        )
    if user_in.email:
        user_by_email = db.query(User).filter(User.email == user_in.email).first()
        if user_by_email:
            raise HTTPException(
                status_code=400,
                detail="The user with this user email already exists in the system.",
            )
            
    user = User(
        email=user_in.email,
        phone=user_in.phone,
        full_name=user_in.full_name,
        hashed_password=security.get_password_hash(user_in.password),
        is_active=True,
    )
    db.add(user)
    db.commit()
    db.refresh(user)
    return user

@router.post("/register/driver", response_model=DriverSchema)
def register_driver(
    *,
    db: Session = Depends(deps.get_db),
    driver_in: DriverCreate,
) -> Any:
    """
    Create new driver.
    """
    driver = db.query(Driver).filter(Driver.phone == driver_in.phone).first()
    if driver:
        raise HTTPException(
            status_code=400,
            detail="The driver with this phone already exists.",
        )
    
    driver = Driver(
        email=driver_in.email,
        phone=driver_in.phone,
        full_name=driver_in.full_name,
        hashed_password=security.get_password_hash(driver_in.password),
        national_id_card_url=driver_in.national_id_card_url,
        is_active=True,
        is_approved=False, # Drivers must be approved
    )
    db.add(driver)
    db.commit()
    db.refresh(driver)
    return driver
