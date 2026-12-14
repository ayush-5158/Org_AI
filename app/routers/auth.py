from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from app.database.connection import get_db
from app.models.user import User
from app.schemas.user import UserCreate, UserRead
from app.core.security import hash_password

router = APIRouter(
    prefix="/auth",
    tags=["Authentication"]
)

@router.post("/register",response_model=UserRead)
def register_user(user:UserCreate, db : Session = Depends(get_db)):
    #check if existing username exist
    existing_username = db.query(User).filter(User.username==user.username).first()

    if existing_username:
        raise HTTPException(status_code=400,detail= "Username already registered.")

    # check for email

    existing_email = db.query(User).filter(User.email==user.email).first()
    if existing_email:
        raise HTTPException(status_code=400,detail= "Email already registered.")

    hashed_password = hash_password(user.password)

    new_user = User(username = user.username, email = user.email, hashed_password = hashed_password)

    db.add(new_user)
    db.commit()
    db.refresh(new_user)

    return new_user
