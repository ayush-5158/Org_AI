from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from app.database.connection import get_db
from app.models.user import User
from app.schemas.user import UserCreate, UserRead,UserLogin,Token
from app.core.security import hash_password,verify_password,create_access_token
from app.core.dependencies import get_current_user
from app.core.roles import ADMIN
from app.core.dependencies import require_role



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


@router.post("/login",response_model=Token)
def login(user : UserLogin, db : Session = Depends(get_db)):

    find_user = db.query(User).filter(User.email == user.email).first()

    if not find_user:
        raise HTTPException(status_code=401,detail="Invalid Credentials.")

    verification = verify_password(user.password,find_user.hashed_password)

    if not verification:
        raise HTTPException(status_code=401,detail="Invalid Credentials.")

    token = create_access_token({"sub":str(find_user.id)})

    return {
        "access_token": token,
        "token_type": "bearer"
    }

@router.get("/me",response_model=UserRead)
def me(current_user : User = Depends(get_current_user)):
    return current_user

@router.get("/admin")
def admin(current_user : User = Depends(require_role([ADMIN]))):
    return {
        "message":"Welcome Admin",
        "username":current_user.username,
        "role":current_user.role
    }
