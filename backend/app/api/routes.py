from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from typing import Optional
from app.core.database import get_db
from app.models.location import Location
from app.services.routing_engine import PairwiseRouter
from app.services.geocoding_service import GeocodingService

router = APIRouter(prefix="/routes", tags=["routes"])
router_engine = PairwiseRouter()
geocoding_service = GeocodingService()

@router.get("/")
def get_route(
    origin_name: str, 
    destination_name: str, 
    stops: Optional[str] = Query(None, description="Comma-separated list of stop locations"),
    categories: Optional[str] = Query(None, description="Comma-separated list of categories to filter corridor gems"),
    db: Session = Depends(get_db)
):
    # 1. Resolve origin and destination
    origin = geocoding_service.resolve_location(origin_name)
    destination = geocoding_service.resolve_location(destination_name)
    
    if not origin.get("latitude") or not origin.get("longitude"):
        raise HTTPException(status_code=400, detail=f"Could not resolve origin: {origin_name}")
        
    if not destination.get("latitude") or not destination.get("longitude"):
        raise HTTPException(status_code=400, detail=f"Could not resolve destination: {destination_name}")
        
    waypoints = [origin]
    
    matched_stops = []
    if stops:
        stop_names = [s.strip() for s in stops.split(",") if s.strip()]
        for stop_name in stop_names:
            stop = geocoding_service.resolve_location(stop_name)
            if not stop.get("latitude") or not stop.get("longitude"):
                raise HTTPException(status_code=400, detail=f"Could not resolve stop: {stop_name}")
            matched_stops.append(stop)
            waypoints.append(stop)
            
    waypoints.append(destination)
    
    # 2. Get available gems for corridor filtering
    query = db.query(Location)
    if categories:
        cats = [c.strip() for c in categories.split(",") if c.strip()]
        query = query.filter(Location.category.in_(cats))
        
    all_locations = query.all()
    available_gems = [{"id": loc.id, "name": loc.name, "latitude": loc.latitude, "longitude": loc.longitude, "category": loc.category} for loc in all_locations]
    
    # 3. Calculate multi-routes
    route_info = router_engine.calculate_multi_route(waypoints, available_gems=available_gems)
    
    if route_info.get("status") != "success":
        raise HTTPException(status_code=500, detail=route_info.get("message", "Failed to calculate route alternatives"))
        
    # 4. Return response
    return {
        "matched_origin": origin,
        "matched_stops": matched_stops,
        "matched_destination": destination,
        "routes": route_info.get("routes", [])
    }
