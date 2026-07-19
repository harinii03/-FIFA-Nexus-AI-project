import datetime
from sqlalchemy import Column, Integer, String, Float, DateTime, Enum, ForeignKey
from sqlalchemy.orm import relationship
import enum
from database import Base

class UserRole(str, enum.Enum):
    FAN = "fan"
    VOLUNTEER = "volunteer"
    VENUE_STAFF = "venue_staff"
    SECURITY = "security"
    MEDICAL = "medical"
    TRANSPORTATION = "transportation"
    ORGANIZER = "organizer"

class IncidentStatus(str, enum.Enum):
    REPORTED = "reported"
    DISPATCHED = "dispatched"
    RESOLVED = "resolved"

class User(Base):
    __tablename__ = "users"

    id = Column(Integer, primary_key=True, index=True)
    username = Column(String, unique=True, index=True, nullable=False)
    email = Column(String, unique=True, index=True, nullable=False)
    password_hash = Column(String, nullable=False)
    role = Column(Enum(UserRole), default=UserRole.FAN, nullable=False)
    created_at = Column(DateTime, default=datetime.datetime.utcnow)

    assigned_incidents = relationship("Incident", back_populates="assigned_responder")

class StadiumTelemetry(Base):
    __tablename__ = "stadium_telemetry"

    id = Column(Integer, primary_key=True, index=True)
    timestamp = Column(DateTime, default=datetime.datetime.utcnow)
    crowd_density = Column(Float, nullable=False)
    parking_occupancy = Column(Float, nullable=False)
    avg_food_queue_seconds = Column(Integer, nullable=False)
    avg_entry_gate_seconds = Column(Integer, nullable=False)
    weather_condition = Column(String, nullable=True)
    temperature_c = Column(Float, nullable=True)

class Incident(Base):
    __tablename__ = "incidents"

    id = Column(Integer, primary_key=True, index=True)
    title = Column(String, nullable=False)
    description = Column(String, nullable=True)
    severity = Column(String, nullable=False) # 'low', 'medium', 'high', 'critical'
    location = Column(String, nullable=False) # e.g. 'Section B', 'Gate 5'
    status = Column(Enum(IncidentStatus), default=IncidentStatus.REPORTED)
    created_at = Column(DateTime, default=datetime.datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.datetime.utcnow, onupdate=datetime.datetime.utcnow)

    assigned_to_id = Column(Integer, ForeignKey("users.id"), nullable=True)
    assigned_responder = relationship("User", back_populates="assigned_incidents")
