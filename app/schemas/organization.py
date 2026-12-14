from pydantic import BaseModel
from datetime import datetime
from typing import Optional

class OrganizationCreate(BaseModel):
    name : str
    description : Optional[str] = None

class OrganizationRead(BaseModel):
    id : int
    name : str
    description : Optional[str] = None
    created_at : datetime
    updated_at : datetime

    model_config = {
        'from_attributes' : True
    }

