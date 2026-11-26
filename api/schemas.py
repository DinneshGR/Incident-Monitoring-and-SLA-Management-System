
from datetime import datetime
from typing import Optional

from pydantic import BaseModel


class IncidentResponse(BaseModel):
    incident_id: int
    incident_number: str
    title: str
    severity: str
    status: Optional[str] = None
    created_at: Optional[datetime] = None

    class Config:
        from_attributes = True


class IncidentActionResponse(BaseModel):
    message: str
    incident_number: str
    status: str


class HealthResponse(BaseModel):
    status: str
    database: str
