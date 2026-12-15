from fastapi import APIRouter, Depends,HTTPException
from app.schemas.organization import OrganizationRead,OrganizationCreate,OrganizationMemberRead
from sqlalchemy.orm import Session
from app.database.connection import get_db
from app.models.organization import Organizations
from app.models.user import User
from app.core.roles import ADMIN,EMPLOYEE
from app.core.dependencies import get_current_user
from app.core.dependencies import require_role
from typing import List


router = APIRouter(
    prefix="/organization",
    tags=["Organization"]
)

@router.post("/create_organization",response_model=OrganizationRead)
def create_organization(organization: OrganizationCreate,db : Session = Depends(get_db),current_user : User= Depends(get_current_user)):
    if current_user.organization_id:
        raise HTTPException(status_code=403,detail="User already in different organization")
    new_org = Organizations(name = organization.name, description = organization.description)
    try :
        db.add(new_org)
        db.flush()
        current_user.organization_id = new_org.id
        current_user.role = ADMIN
        db.commit()
        db.refresh(new_org)
    except Exception:
        db.rollback()
        raise 

    return new_org

@router.get("/my-organization",response_model=OrganizationRead)
def my_organization(current_user : User = Depends(get_current_user), db : Session= Depends(get_db)):
    org_id = current_user.organization_id
    if org_id is None:
        raise HTTPException(status_code=404,detail="No org Found")

    org = db.query(Organizations).filter(Organizations.id == org_id).first()
    if org is None:
        raise HTTPException(status_code=404,detail="No org Found")

    return org

@router.put('/update',response_model=OrganizationRead)
def update_organization(updates:OrganizationCreate,current_user : User = Depends(require_role([ADMIN])),db:Session=Depends(get_db)):
    org_id = current_user.organization_id
    if org_id is None:
        raise HTTPException(status_code=404,detail="No org Found")


    org = db.query(Organizations).filter(Organizations.id == org_id).first()
    if org is None:
        raise HTTPException(status_code=404,detail="org not found")
    org.name = updates.name
    org.description = updates.description
    db.commit()
    db.refresh(org)
    return org

@router.get("/members",response_model=List[OrganizationMemberRead])
def get_members(current_user : User = Depends(get_current_user), db : Session = Depends(get_db)):
    org_id = current_user.organization_id
    if org_id is None:
        raise HTTPException(status_code=404,detail="org not found")

    members = db.query(User).filter(User.organization_id == org_id).all()

    return members

@router.delete("/delete")
def delete(current_user : User = Depends(require_role([ADMIN])),db : Session = Depends(get_db)):
    org_id = current_user.organization_id
    if org_id is None:
        raise HTTPException(status_code=404,detail="org not found")

    org = db.query(Organizations).filter(Organizations.id == org_id).first()

    if org is None:
        raise HTTPException(status_code=404,detail="org not found")
    
    members = db.query(User).filter(User.organization_id == org_id).all()
    try:
        for member in members:
            member.role = EMPLOYEE
            member.organization_id = None

        db.delete(org)
        db.commit()

        return {
            "message":"Organisation Deleted Successfully"
        }
    except Exception:
        db.rollback()
        raise

