from jose import jwt, JWTError
from datetime import datetime, timedelta
from app.schemas import TokenData, Token
from app.database import get_db
from app.models import User
from app.config import settings
from fastapi import Depends, status, HTTPException
from fastapi.security import OAuth2PasswordBearer
from sqlalchemy.orm import Session

oauth2_scheme = OAuth2PasswordBearer(tokenUrl='login')

# Secret Key
# Algorithm
# Expiration Time

SECRET_KEY = settings.secret_key
ALGORITHM = settings.algorithm
ACCESS_TOKEN_EXPIRE_MINUTES = settings.access_token_expire_minutes #minutes

def create_token(data: dict):
    to_encode = data.copy()
    expire = datetime.utcnow() + timedelta(minutes=ACCESS_TOKEN_EXPIRE_MINUTES)
    to_encode.update({"exp": expire})
    jwt_token = jwt.encode(to_encode, SECRET_KEY, algorithm=ALGORITHM)
    return jwt_token

def verify_token(token: str, credentials_exception): #credentials_exception -> this is for in case when anything wrong happens.
    try:
        token_decode = jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])
        id:str = token_decode.get("user_id") 

        if id is None:
            raise credentials_exception

        token_data = TokenData(id=id)
    except JWTError:
        raise credentials_exception

    return token_data

# this is usefull as when we need to have extra security i.e., only a user who is logged in can create posts we can add this as dependency.
def get_current_user(token: str = Depends(oauth2_scheme), db: Session = Depends(get_db)):
    credentials_exception = HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Could not validate credentials", headers={"WWW-Authenticate": "Bearer"})


    # here we have id with ourselves, we can fetch the user from DB itself here only.
    # That way, we can attach user to any path operation and then we can perform any necessary logic.
    # If u want each of path operation to fetch the user themselves, they have id they can do themselves, if u want to automatically do here u can do that here also. 

    token = verify_token(token, credentials_exception)

    user = db.query(User).filter(User.id == token.id).first()

    # this is for handling the case when token is valid but user has been deleted from DB, in that case, in every route we will have user as NONE.
    if not User:
        raise credentials_exception

    return user