from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from typing import List
import sys
sys.path.append("..")

import models
import schemas
from database import get_db
from routers.auth import get_current_user, check_role

router = APIRouter(prefix="/telemetry", tags=["telemetry"])

# Telemetry streams
@router.post("/", response_model=schemas.TelemetryResponse)
def create_telemetry_reading(
    telemetry: schemas.TelemetryCreate, 
    db: Session = Depends(get_db),
    current_user: models.User = Depends(check_role([models.UserRole.ORGANIZER, models.UserRole.VENUE_STAFF]))
):
    new_reading = models.StadiumTelemetry(**telemetry.model_dump())
    db.add(new_reading)
    db.commit()
    db.refresh(new_reading)
    return new_reading

@router.get("/latest", response_model=schemas.TelemetryResponse)
def get_latest_telemetry(db: Session = Depends(get_db)):
    reading = db.query(models.StadiumTelemetry).order_by(models.StadiumTelemetry.timestamp.desc()).first()
    if not reading:
        # Generate default baseline if empty
        reading = models.StadiumTelemetry(
            crowd_density=65.0,
            parking_occupancy=70.0,
            avg_food_queue_seconds=240,
            avg_entry_gate_seconds=90,
            weather_condition="Sunny",
            temperature_c=24.5
        )
        db.add(reading)
        db.commit()
        db.refresh(reading)
    return reading

# Incident tracking
@router.post("/incidents", response_model=schemas.IncidentResponse)
def create_incident(
    incident: schemas.IncidentCreate,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(get_current_user)
):
    new_inc = models.Incident(**incident.model_dump())
    new_inc.status = models.IncidentStatus.REPORTED
    db.add(new_inc)
    db.commit()
    db.refresh(new_inc)
    return new_inc

@router.get("/incidents", response_model=List[schemas.IncidentResponse])
def get_active_incidents(db: Session = Depends(get_db)):
    return db.query(models.Incident).filter(models.Incident.status != models.IncidentStatus.RESOLVED).all()

@router.put("/incidents/{incident_id}", response_model=schemas.IncidentResponse)
def update_incident(
    incident_id: int,
    updates: schemas.IncidentUpdate,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(check_role([
        models.UserRole.ORGANIZER, 
        models.UserRole.SECURITY, 
        models.UserRole.MEDICAL
    ]))
):
    db_inc = db.query(models.Incident).filter(models.Incident.id == incident_id).first()
    if not db_inc:
        raise HTTPException(status_code=404, detail="Incident not found")
    
    if updates.status:
        db_inc.status = updates.status
    if updates.assigned_to_id:
        db_inc.assigned_to_id = updates.assigned_to_id
        
    db.commit()
    db.refresh(db_inc)
    return db_inc
