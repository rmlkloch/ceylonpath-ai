from typing import Optional
from pydantic import BaseModel, ConfigDict

class LocationBase(BaseModel):
    name: str
    description: Optional[str] = None
    latitude: float
    longitude: float
    category: str
    is_verified: bool = False
    sensitivity_level: str = "Low"

class LocationCreate(LocationBase):
    pass

class LocationResponse(LocationBase):
    id: int

    model_config = ConfigDict(from_attributes=True)
