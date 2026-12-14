from app.core.security import verify_access_token
from app.database.connection import get_db
from sqlalchemy.orm import Session
from app.models.user import User
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from fastapi import HTTPException,Depends
from app.core.roles import ADMIN,MANAGER,EMPLOYEE
from typing import List

oauth2_scheme = HTTPBearer()
def get_current_user(credentials: HTTPAuthorizationCredentials = Depends(oauth2_scheme), db: Session = Depends(get_db)):
    payload = verify_access_token(credentials.credentials)

    if not payload:
        raise HTTPException(status_code=401,detail="Unauthorized or Invalid Token")

    user_id = (payload.get("sub"))
    if user_id is None:
        raise HTTPException(status_code=401,detail="Invalid token payload")

    try:
        user_id = int(user_id)
    except (ValueError, TypeError):
        raise HTTPException(
            status_code=401,
            detail="Invalid user ID in token"
        )
    
    current_user = db.query(User).filter(User.id == user_id).first()

    if not current_user:
        raise HTTPException(status_code=401,detail="user not found")

    return current_user



def require_role(allowed_roles : List[str]):
    def role_checker(current_user: User = Depends(get_current_user)):
        if current_user.role not in allowed_roles:
            raise HTTPException(status_code=403,detail="You don't have permission to access this resource")

        return current_user

    return role_checker