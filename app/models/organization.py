from sqlalchemy import Column,String,Integer,Text,DateTime
from app.database.connection import Base
from datetime import datetime,timezone

class Organizations(Base):
    __tablename__ = "organizations"
    id = Column(Integer,primary_key=True)
    name = Column(String(100),nullable=False)
    description = Column(Text,nullable=True)
    created_at = Column(DateTime(timezone=True), default=lambda: datetime.now(timezone.utc), nullable=False)
    updated_at = Column(DateTime(timezone=True), default=lambda: datetime.now(timezone.utc),onupdate=lambda: datetime.now(timezone.utc),nullable=False)