from fastapi import Depends, HTTPException, status
from fastapi.security import SecurityScopes
from jose import JWTError,jwt
from sqlalchemy.orm import Session
from authentication.database import get_db
from .model import User
from .schema import UserLogin, UserRegister
from .exception import *
from passlib.context import CryptContext
from datetime import datetime, timedelta
import os
from dotenv import load_dotenv
from .security import oauth2_scheme

load_dotenv()

SECRET_KEY = os.getenv("SECRET_KEY")
ALGORITHM = os.getenv("ALGORITHM")
ACCESS_TOKEN_EXPIRE_MINUTES = int(os.getenv("ACCESS_TOKEN_EXPIRE_MINUTES", 30))

pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")

def hash_password(password: str):
    return pwd_context.hash(password)

def verify_password(plain_password, hashed_password):
    return pwd_context.verify(plain_password, hashed_password)


def create_access_token(data: dict):
    to_encode = data.copy()
    expire = datetime.utcnow() + timedelta(minutes=ACCESS_TOKEN_EXPIRE_MINUTES)
    to_encode.update({"exp": expire})
    return jwt.encode(to_encode, SECRET_KEY, algorithm=ALGORITHM)

#registering user
def register_user(db: Session, user_data: UserRegister):
    
    existing_user = db.query(User).filter(User.email == user_data.email).first()
    
    if existing_user:
        raise email_already_exists()
    
    hashed_password = hash_password(user_data.password)

    new_user = User(
        name=user_data.name,
        email=user_data.email,
        password=hashed_password
    )

    db.add(new_user)
    db.commit()
    db.refresh(new_user)

    return new_user

#logging in user
def login_user(db: Session, email: str, password: str):
    user = db.query(User).filter(User.email == email).first()
    if not user:
        raise user_not_found()

    if not verify_password(password, user.password):
        raise invalid_credentials()

    # ---- SCOPES LOGIC (temporary hardcoded) ----
    scopes = ["user"]
    if email == "admin@test.com":   # demo admin condition
        scopes.append("admin")

    access_token = create_access_token({
        "sub": str(user.id),
        "scopes": scopes
    })

    return {"access_token": access_token, "token_type": "bearer"}
    

#get current user profile
def get_current_user(
    security_scopes: SecurityScopes,
    token: str = Depends(oauth2_scheme),
    db: Session = Depends(get_db)
):
    credentials_exception = HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail="Could not validate credentials",
        headers={"WWW-Authenticate": "Bearer"},
    )

    try:
        payload = jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])
        user_id = payload.get("sub")
        token_scopes = payload.get("scopes", [])
        if user_id is None:
            raise credentials_exception
    except JWTError:
        raise credentials_exception

    # ---- SCOPE CHECKING ----
    for scope in security_scopes.scopes:
        if scope not in token_scopes:
            raise HTTPException(status_code=403, detail="Not enough permissions")

    user = db.query(User).filter(User.id == int(user_id)).first()
    if user is None:
        raise user_not_found()

    return user

#admin access
def require_admin(current_user: User = Depends(get_current_user)):
    if current_user.role != "admin":
        raise HTTPException(status_code=403, detail="Admin access required")
    return current_user