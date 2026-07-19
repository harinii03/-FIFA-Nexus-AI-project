from pydantic import BaseModel, EmailStr
from typing import Optional, List
import datetime
from models import UserRole, IncidentStatus

class UserBase(BaseModel):
    username: str
    email: EmailStr
    role: UserRole

class UserCreate(UserBase):
    password: str

class UserResponse(UserBase):
    id: int
    created_at: datetime.datetime

    class Config:
        from_attributes = True

class Token(BaseModel):
    access_token: str
    token_type: str

class TokenData(BaseModel):
    username: Optional[str] = None
    role: Optional[UserRole] = None

class TelemetryBase(BaseModel):
    crowd_density: float
    parking_occupancy: float
    avg_food_queue_seconds: int
    avg_entry_gate_seconds: int
    weather_condition: Optional[str] = None
    temperature_c: Optional[float] = None

class TelemetryCreate(TelemetryBase):
    pass

class TelemetryResponse(TelemetryBase):
    id: int
    timestamp: datetime.datetime

    class Config:
        from_attributes = True

class IncidentBase(BaseModel):
    title: str
    description: Optional[str] = None
    severity: str
    location: str

class IncidentCreate(IncidentBase):
    pass

class IncidentUpdate(BaseModel):
    status: Optional[IncidentStatus] = None
    assigned_to_id: Optional[int] = None

class IncidentResponse(IncidentBase):
    id: int
    status: IncidentStatus
    created_at: datetime.datetime
    updated_at: datetime.datetime
    assigned_to_id: Optional[int] = None

    class Config:
        from_attributes = True
