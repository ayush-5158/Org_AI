from sqlalchemy import Column,Integer,String,Text,DateTime,ForeignKey
from app.database.connection import Base
from datetime import datetime,timezone,timedelta

def get_current_time():
    return datetime.now(timezone.utc)

def time():
    return get_current_time() + timedelta(days=3)

class Tasks(Base):
    __tablename__ = "tasks"
    id = Column(Integer,primary_key=True)
    title = Column(String(100),nullable= False)
    description = Column(Text,nullable=True)
    status = Column(String(20),default='pending',nullable=False)
    priority = Column(String(20),default='medium',nullable=True)
    due_date = Column(DateTime(timezone=True),default=time,nullable=False)
    project_id = Column(Integer,ForeignKey('projects.id'),nullable=False)
    assigned_to = Column(Integer, ForeignKey("users.id"),nullable=False)
    created_at = Column(DateTime(timezone=True),default=get_current_time,nullable=False)
    updated_at = Column(DateTime(timezone=True),default=get_current_time,onupdate=get_current_time,nullable=False)

