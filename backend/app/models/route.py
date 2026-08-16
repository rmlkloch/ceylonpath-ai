from sqlalchemy import Column, Float, ForeignKey, Integer
from app.core.database import Base

class RouteSegment(Base):
    __tablename__ = "route_segments"

    id = Column(Integer, primary_key=True, index=True)
    start_location_id = Column(Integer, ForeignKey("locations.id"), nullable=False)
    end_location_id = Column(Integer, ForeignKey("locations.id"), nullable=False)
    estimated_drive_time_mins = Column(Integer, nullable=False)
    distance_km = Column(Float, nullable=False)
