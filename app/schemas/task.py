from pydantic import BaseModel
from typing import Optional
from datetime import datetime

class TaskCreate(BaseModel):
    title : str
    description : Optional[str] = None
    status : str = 'pending'
    priority : str = 'medium'
    due_date: Optional[datetime] = None

class TaskRead(BaseModel):
    id : int
    title : str
    description : Optional[str] = None
    status : str
    priority : str
    due_date : datetime
    project_id : int
    assigned_to : int
    created_at : datetime
    updated_at : datetime

    model_config={
        'from_attributes':True
    }

class TaskUpdate(BaseModel):
    title : Optional[str] = None
    description : Optional[str] = None
    status : Optional[str] = None
    priority : Optional[str] = None
    due_date : Optional[datetime] = None
    assigned_to : Optional[int] = None
    