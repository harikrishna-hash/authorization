from fastapi import APIRouter, Depends, Security
from sqlalchemy.orm import Session
from authentication.database import get_db
from .schema import *
from .service import *
from fastapi.security import OAuth2PasswordRequestForm

router = APIRouter(prefix="/user", tags=["User"])

@router.post("/register")
def register(user: UserRegister, db: Session = Depends(get_db)):
    register_user(db, user)
    return {"message": "User registered successfully"}

@router.post("/login", response_model=Token)
def login(
    form_data: OAuth2PasswordRequestForm = Depends(),
    db: Session = Depends(get_db)
):
    token = login_user(db, form_data.username, form_data.password)
    return token

@router.get("/me")
def read_users_me(current_user = Security(get_current_user, scopes=["user"])):
    return current_user

@router.get("/admin")
def admin_only(current_user = Security(get_current_user, scopes=["admin"])):
    return {"msg": "Welcome Admin"}