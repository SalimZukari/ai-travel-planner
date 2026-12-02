# schemas.py
from pydantic import BaseModel
from datetime import datetime
from typing import Optional

# --- Input schemas (what the frontend sends) ---

class TripRequestCreate(BaseModel):
    description: str
    destination_ids: list[int]  # ordered list, index = travel order


# --- Output schemas (what the API returns) ---

class DestinationOut(BaseModel):
    id: int
    name: str
    iso2: str
    latitude: float
    longitude: float

    model_config = {"from_attributes": True}


class ItineraryOut(BaseModel):
    id: int
    content: str
    created_at: datetime

    model_config = {"from_attributes": True}

class TripDestinationOut(BaseModel):
    order_index: int
    destination: DestinationOut

    model_config = {"from_attributes": True}

class TripOut(BaseModel):
    id: int
    description: str
    created_at: datetime
    destinations: list[TripDestinationOut]
    itinerary: Optional[ItineraryOut]

    model_config = {"from_attributes": True}