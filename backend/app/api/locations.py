from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from typing import List

from app.core.database import get_db
from app.models.location import Location
from app.schemas.location import LocationCreate, LocationResponse
from app.services.moderation_engine import AIModerator

moderator = AIModerator()

router = APIRouter(prefix="/locations", tags=["locations"])

@router.get("/", response_model=List[LocationResponse])
def get_locations(skip: int = 0, limit: int = 100, db: Session = Depends(get_db)):
    locations = db.query(Location).offset(skip).limit(limit).all()
    return locations

@router.post("/", response_model=LocationResponse, status_code=status.HTTP_201_CREATED)
def create_location(location: LocationCreate, db: Session = Depends(get_db)):
    mod_result = moderator.analyze_submission(location.description)
    if not mod_result["is_safe"]:
        raise HTTPException(status_code=400, detail="Submission rejected by AI moderation.")
        
    db_location = Location(**location.model_dump())
    db_location.is_verified = False  # Ensure default to False
    db.add(db_location)
    db.commit()
    db.refresh(db_location)
    return db_location

@router.patch("/{location_id}/verify", response_model=LocationResponse)
def verify_location(location_id: int, db: Session = Depends(get_db)):
    db_location = db.query(Location).filter(Location.id == location_id).first()
    if not db_location:
        raise HTTPException(status_code=404, detail="Location not found")
    
    db_location.is_verified = True
    db.commit()
    db.refresh(db_location)
    return db_location

@router.delete("/{location_id}")
def delete_location(location_id: int, db: Session = Depends(get_db)):
    db_location = db.query(Location).filter(Location.id == location_id).first()
    if not db_location:
        raise HTTPException(status_code=404, detail="Location not found")
    
    db.delete(db_location)
    db.commit()
    return {"message": "Location rejected and deleted successfully"}
