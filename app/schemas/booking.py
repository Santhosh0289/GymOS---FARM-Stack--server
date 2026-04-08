from pydantic import BaseModel
from datetime import datetime

class BookingOut(BaseModel):
    id: str
    booking_type: str
    reference_id: str
    scheduled_at: datetime
    status: str
    notes: str | None
    created_at: datetime