from sqlalchemy import Column, Integer, String, Text, DateTime
from datetime import datetime
from .db import Base

class Paste(Base):
    __tablename__ = "pastes"

    id = Column(Integer, primary_key=True, index=True)
    slug = Column(String, unique=True, index=True)  # The short URL ID
    content = Column(Text, nullable=False)
    language = Column(String, default="text")
    created_at = Column(DateTime, default=datetime.utcnow)