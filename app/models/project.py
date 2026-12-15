from sqlalchemy import Column,String,Integer,Text,ForeignKey,DateTime
from datetime import datetime,timezone
from app.database.connection import Base

def get_current_time():
    return datetime.now(timezone.utc)

class Projects(Base):
    __tablename__ = "projects"
    id = Column(Integer,primary_key=True)
    name = Column(String(100),nullable=False)
    description = Column(Text,nullable=True)
    status = Column(String(20),default="active",nullable=False)
    organization_id = Column(Integer,ForeignKey("organizations.id"),nullable=False)
    created_at = Column(DateTime(timezone=True),default=get_current_time,nullable=False)
    updated_at = Column(DateTime(timezone=True),default=get_current_time,onupdate=get_current_time,nullable=False)