from fastapi import APIRouter,Depends,HTTPException
from sqlalchemy.orm import Session
from app.schemas.project import ProjectCreate, ProjectRead, ProjectUpdate
from app.models.project import Projects
from app.database.connection import get_db
from app.models.user import User
from app.core.dependencies import require_role,get_current_user
from app.core.roles import ADMIN,MANAGER
from typing import List


router = APIRouter(
    prefix="/project",
    tags=["Project"]
)

@router.post("/create",response_model=ProjectRead)
def create_project(project : ProjectCreate,current_user : User = Depends(require_role([ADMIN,MANAGER])) ,db : Session = Depends(get_db)):
    if current_user.organization_id is None:
        raise HTTPException(status_code=403,detail="Not associated with any organization.")
    new_project = Projects(name = project.name,description = project.description)
    try :
        db.add(new_project)
        new_project.organization_id = current_user.organization_id
        db.commit()
        db.refresh(new_project)
    except Exception:
        db.rollback()
        raise

    return new_project

@router.get("/all",response_model=List[ProjectRead])
def get_all_projects(current_user : User = Depends(get_current_user), db : Session = Depends(get_db)):
    org_id = current_user.organization_id
    if org_id is None:
        raise HTTPException(status_code=403,detail="Not associated with any organization.") 

    all_projects = db.query(Projects).filter(Projects.organization_id == org_id).all()

    return all_projects

@router.get("/{project_id}",response_model=ProjectRead)
def get_project(project_id : int , current_user : User = Depends(get_current_user), db : Session = Depends(get_db)):
    if current_user.organization_id is None:
        raise HTTPException(status_code=403,detail="Not associated with any organization.") 
    
    project = db.query(Projects).filter(Projects.id == project_id).first()

    if project is None:
        raise HTTPException(status_code=404,detail="Project Not Found.")

    if project.organization_id != current_user.organization_id:
        raise HTTPException(status_code=403,detail="Access Denied.") 

    return project

@router.put("/{project_id}",response_model=ProjectRead)
def update_project(updates: ProjectUpdate, project_id : int , current_user : User = Depends(require_role([ADMIN,MANAGER])), db : Session = Depends(get_db)):
    if current_user.organization_id is None:
        raise HTTPException(status_code=403,detail="Not associated with any organization.") 

    project = db.query(Projects).filter(Projects.id == project_id).first()

    if project is None:
        raise HTTPException(status_code=404,detail="Project Not Found.")

    if project.organization_id != current_user.organization_id:
        raise HTTPException(status_code=403,detail="Access Denied.") 

    updated_data = updates.model_dump(exclude_unset=True)

    if not updated_data:
        raise HTTPException(status_code=400,detail="No fields provided for updations.") 

    for key,val in updated_data.items():
        setattr(project,key,val)

    db.commit()
    db.refresh(project)

    return project

@router.delete("/delete/{project_id}")
def delete_project(project_id : int , current_user : User = Depends(require_role([ADMIN])) , db : Session = Depends(get_db)):
    if current_user.organization_id is None:
        raise HTTPException(status_code=403,detail="Not associated with any organization.") 
    
    project = db.query(Projects).filter(Projects.id == project_id).first()
    
    if project is None:
        raise HTTPException(status_code=404,detail="Project Not Found.")
    
    if project.organization_id != current_user.organization_id:
        raise HTTPException(status_code=403,detail="Access Denied.") 

    db.delete(project)
    db.commit()
    return {
        "message" : "Project Deleted Successfully."
    }