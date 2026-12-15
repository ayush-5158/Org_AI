from pydantic import BaseModel
from typing import Optional
from datetime import datetime

class ProjectCreate(BaseModel):
    name : str
    description : Optional[str] = None

class ProjectRead(BaseModel):
    id : int
    name : str
    description : Optional[str] = None
    status : str
    organization_id : int
    created_at : datetime
    updated_at : datetime

    model_config = {
        'from_attributes':True
    }

class ProjectUpdate(BaseModel):
    name : Optional[str] = None
    description : Optional[str] = None
    status : Optional[str] = None
