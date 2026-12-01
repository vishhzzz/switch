# from .. import models, schemas, utils --> .. means up a directory
from app import models
from app.utils import hash
from app.schemas import UserCreate, UserResponse
from sqlalchemy.orm import Session
from fastapi import FastAPI, Response, status, HTTPException, Depends, APIRouter
from app.database import get_db

router = APIRouter(
    prefix="/users",
    tags=['Users']
)




# USERS
@router.post('/', status_code=status.HTTP_201_CREATED, response_model=UserResponse)
def create_user(user: UserCreate, db: Session = Depends(get_db)):

    # We are storing user password in plain text which is very bad in terms of security.
    # Ideally we must store the hash of that password.
    # we'll need passlib - take care of hashing and bcrypt - algo

    # before we create user, we need to encrypt the password.
    user.password = hash(user.password)

    new_user = models.User(**user.model_dump()) #dict() is now depricated.
    db.add(new_user)
    db.commit()
    db.refresh(new_user)
    return new_user

@router.get('/{id}', response_model=UserResponse)
def get_user(id: int, db: Session = Depends(get_db)):
    user = db.query(models.User).filter(models.User.id == id).first()

    if not user:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=f"User with id {id} does not exist")

    return user