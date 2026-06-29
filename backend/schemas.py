from pydantic import BaseModel
from datetime import datetime


class ClipCreate(BaseModel):
    content: str
    content_type: str = "text"


class ClipResponse(BaseModel):
    id: int
    content: str
    content_type: str
    is_pinned: bool
    created_at: datetime

    class Config:
        from_attributes = True