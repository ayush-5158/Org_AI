from app.core.security import verify_access_token
from app.database.connection import get_db
from sqlalchemy.orm import Session
from app.models.user import User
from fastapi.security import OAuth2PasswordBearer
from fastapi import HTTPException,Depends


oauth2_scheme = OAuth2PasswordBearer(tokenUrl="/auth/login")

def get_current_user(token : str = Depends(oauth2_scheme), db: Session = Depends(get_db)):
    payload = verify_access_token(token)

    if not payload:
        raise HTTPException(status_code=401,detail="Unauthorized or Invalid Token")

    user_id = int(payload.get("sub"))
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



