from sqlalchemy import Boolean, Column, Float, Integer, String, Text
from app.core.database import Base

class Location(Base):
    __tablename__ = "locations"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String, index=True, nullable=False)
    description = Column(Text, nullable=True)
    latitude = Column(Float, nullable=False)
    longitude = Column(Float, nullable=False)
    category = Column(String, index=True, nullable=False)
    is_verified = Column(Boolean, default=False)
    sensitivity_level = Column(String, default="Low")
