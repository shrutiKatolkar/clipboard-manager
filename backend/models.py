from sqlalchemy import Column, Integer, Text, Boolean, DateTime, String
from sqlalchemy.sql import func
from database import Base


class ClipItem(Base):
    __tablename__ = "clip_items"

    id = Column(Integer, primary_key=True, index=True)
    content = Column(Text, nullable=False)
    content_type = Column(String(20), default="text")
    is_pinned = Column(Boolean, default=False)
    created_at = Column(DateTime, server_default=func.now())