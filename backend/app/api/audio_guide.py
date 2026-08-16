from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from app.core.database import get_db
from app.services.rag_engine import SpatialRAG
from app.models.location import Location

router = APIRouter(prefix="/audio-guide", tags=["audio-guide"])
rag_service = SpatialRAG()

@router.get("/{location_name}")
def get_audio_guide(location_name: str, db: Session = Depends(get_db)):
    """
    Fetches the verified historical audio script for a given location.
    """
    loc = db.query(Location).filter(Location.name.ilike(f"%{location_name}%")).first()
    facts = loc.description if loc else "No specific facts available."
    script = rag_service.generate_audio_script(location_name, facts)
    audio_url = rag_service.generate_audio_file(script, location_name)
    return {"location": location_name, "script": script, "audio_url": audio_url}
