from fastapi.security import OAuth2PasswordBearer

oauth2_scheme = OAuth2PasswordBearer(
    tokenUrl="/user/login",
    scopes={
        "user": "Normal user access",
        "admin": "Admin access"
    }
)