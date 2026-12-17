from datetime import datetime
from sqlalchemy import Column, Integer, String, Text, DateTime, Boolean
from .db import Base


class Paste(Base):
    __tablename__ = "pastes"

    id = Column(Integer, primary_key=True, index=True)
    slug = Column(String, unique=True, index=True)
    content = Column(Text, nullable=False)
    language = Column(String, default="text")
    created_at = Column(DateTime, default=datetime.utcnow)
    expires_at = Column(DateTime, nullable=True, index=True)
    burn_after_read = Column(Boolean, default=False, nullable=False)