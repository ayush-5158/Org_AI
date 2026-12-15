from fastapi import APIRouter,Depends,HTTPException
from sqlalchemy.orm import Session
from app.schemas.task import TaskCreate,TaskRead,TaskUpdate
from app.models.task import Tasks
from app.models.user import User
from app.models.project import Projects
from app.core.dependencies import get_current_user,require_role
from app.database.connection import get_db
from app.core.roles import ADMIN,MANAGER,EMPLOYEE
from typing import List


router = APIRouter(
    prefix="/task",
    tags=['Tasks']
)

@router.post("/create",response_model=TaskRead)
def create_task(task : TaskCreate, project_id : int, assigned_to : int, current_user : User = Depends(require_role([ADMIN,MANAGER])), db : Session = Depends(get_db)):
    if current_user.organization_id is None:
        raise HTTPException(status_code=403 , detail= "You are not associated with any organizations.")

    project = db.query(Projects).filter(Projects.id == project_id).first()

    if project is None:
        raise HTTPException(status_code=404 , detail= "Project Not Found.")

    if project.organization_id != current_user.organization_id:
        raise HTTPException(status_code=403, detail="You are not authorized to this project")

    employee = db.query(User).filter(User.id == assigned_to).first()

    if employee is None:
        raise HTTPException(status_code=404,detail="Employee Not Found.")

    if employee.role != EMPLOYEE or employee.is_active == False:
        raise HTTPException(status_code=400, detail="Employee not active or User is Not Employee")

    if employee.organization_id != current_user.organization_id:
        raise HTTPException(status_code=403, detail="Employee is not authorized to this project")

    if task.status not in ["pending", "in_progress", "completed"]:
        raise HTTPException(status_code=400, detail="Invalid task status.")
    
    if task.priority not in ["low", "medium", "high"]:
        raise HTTPException(status_code=400, detail="Invalid priority.")

    task_data = task.model_dump(exclude_unset=True)
    if task_data.get("due_date") is None:
        task_data.pop("due_date", None)
    
    new_task = Tasks(**task_data,project_id=project_id,assigned_to=assigned_to)

    try:
        db.add(new_task)
        db.commit()
        db.refresh(new_task)
    except Exception:
        db.rollback()
        raise

    return new_task        

@router.get("/all_task",response_model=List[TaskRead])
def get_tasks(current_user : User = Depends(get_current_user), db : Session = Depends(get_db)):
    if current_user.organization_id is None:
        raise HTTPException(status_code=403 , detail= "You are not associated with any organizations.")
    if current_user.role == EMPLOYEE:
        tasks = db.query(Tasks).filter(Tasks.assigned_to == current_user.id).all()

        return tasks

    elif current_user.role in [ADMIN,MANAGER]:
        tasks = db.query(Tasks).join(Projects,Tasks.project_id == Projects.id).filter(Projects.organization_id==current_user.organization_id).all()

        return tasks

    else:
        raise HTTPException(status_code=403,detail="You are not authorized to access the task")

        
@router.get("/{task_id}",response_model=TaskRead)
def get_task(task_id : int , current_user : User = Depends(get_current_user), db : Session = Depends(get_db)):
    if current_user.organization_id is None:
        raise HTTPException(status_code=403 , detail= "You are not associated with any organizations.")
    task = db.query(Tasks).filter(Tasks.id == task_id).first()
    if not task :
        raise HTTPException(status_code=404,detail= "Task not found")
    if current_user.role == EMPLOYEE:
        if task.assigned_to != current_user.id:
            raise HTTPException(status_code=403, detail="Forbidden")

        return task

    elif current_user.role in [ADMIN,MANAGER]:
        project_id = task.project_id
        project = db.query(Projects).filter(Projects.id == project_id).first()
        if not project :
            raise HTTPException(status_code=404,detail= "Project not found")
        if project.organization_id != current_user.organization_id:
            raise HTTPException(status_code=403, detail="Forbidden")

        return task

    else:
        raise HTTPException(status_code=403,detail="Forbidden")


@router.put("/update/{task_id}",response_model=TaskRead)
def update_task(updates : TaskUpdate,task_id : int , current_user : User = Depends(get_current_user),db : Session = Depends(get_db)):
    if current_user.organization_id is None:
        raise HTTPException(status_code=403, detail= " Not associated with any organization")
    task = db.query(Tasks).filter(Tasks.id == task_id).first()
    if task is None:
        raise HTTPException(status_code=404, detail="Task not found.")

    update_data = updates.model_dump(exclude_unset=True)

    if len(update_data) == 0:
        raise HTTPException(status_code=400, detail="No fields provided.")

    for key, value in update_data.items():
        if key in ["title", "status", "priority", "due_date", "assigned_to"] and value is None:
            raise HTTPException(status_code=400,detail=f"{key} cannot be null.")

    if current_user.role == EMPLOYEE:
        if task.assigned_to != current_user.id:
            raise HTTPException(status_code=403, detail="Access denied.")
        if "status" not in update_data or len(update_data) > 1:
            raise HTTPException(status_code=403,detail="Employee can only update task status.")
        if updates.status not in ["pending", "in_progress", "completed"]:
            raise HTTPException(status_code=400, detail="Invalid status.")
        task.status = updates.status

    elif current_user.role in [ADMIN,MANAGER]:
        project = db.query(Projects).filter(Projects.id == task.project_id).first()
        if project is None or project.organization_id != current_user.organization_id:
            raise HTTPException(status_code=403, detail="Access denied.")

        if "assigned_to" in update_data:
            employee = db.query(User).filter(User.id == updates.assigned_to).first()
            if employee is None:
                raise HTTPException(status_code=404, detail="Employee not found.")
            if employee.role != EMPLOYEE or not employee.is_active:
                raise HTTPException(status_code=400, detail="Invalid employee.")
            if employee.organization_id != current_user.organization_id:
                raise HTTPException(status_code=403, detail="Different organization.")

        if "status" in update_data:
            if updates.status not in ["pending", "in_progress", "completed"]:
                raise HTTPException(status_code=400, detail="Invalid status.")

        if "priority" in update_data:
            if updates.priority not in ["low", "medium", "high"]:
                raise HTTPException(status_code=400, detail="Invalid priority.")

        for key,value in update_data.items():
            setattr(task,key,value)

    else:
        raise HTTPException(status_code=403,detail="Access Denied")

    try :
        db.commit()
        db.refresh(task)

    except Exception:
        db.rollback()
        raise

    return task


@router.delete("/delete/{task_id}")
def delete_task(task_id : int , current_user : User = Depends(require_role([ADMIN,MANAGER])), db : Session = Depends(get_db)):
    if current_user.organization_id is None:
        raise HTTPException(status_code=403, detail= " Not associated with any organization")

    task = db.query(Tasks).filter(Tasks.id == task_id).first()

    if task is None:
        raise HTTPException(status_code=404, detail= " Task not Found.")

    project = db.query(Projects).filter(Projects.id == task.project_id).first()

    if project is None:
        raise HTTPException(status_code=404, detail= " Project not Found")
    if project.organization_id != current_user.organization_id:
        raise HTTPException(status_code=403, detail= "Access Denied")

    db.delete(task)
    db.commit()

    return {
        "message" : "Task Deleted Successfully."
    }