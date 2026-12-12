from app.schemas import authLogin
from sqlalchemy.orm import Session
from fastapi import Response, status, HTTPException, Depends, APIRouter
from fastapi.security.oauth2 import OAuth2PasswordRequestForm
from typing import List
from app.database import get_db
from app import models, utils, oauth2, schemas

router = APIRouter(
    # prefix= "/posts", #not needed right now
    tags=["Authentication"]
)

# since user is going to provide details for login, it makes more sense to have a defined schema.

# def login(userDetail: authLogin, db: Session=Depends(get_db)):
#     # we will first verify that person with that email exists in DB.
#     user = db.query(models.User).filter(models.User.email == userDetail.email).first()

#     if not user:
#         raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Invalid Credentials.")

#     # verifying passwords
#     if not utils.verify_pass(userDetail.password, user.password):
#         raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Invalid Credentials.")

#     # user verified
#     # create and return token
#     # return {"detail": "User Verified Successfully."}

#     access_token = oauth2.create_token(data = {'user_id': user.id})
#     return {"access_token": access_token, "token_type": "bearer"}

    # **********************************************************
    # Instead of passing it in body, we r going to use a built in utility in FastAPI, 
    # fastapi.security.oauth2 -> OAuth2PasswordRequestForm
@router.post('/login', response_model=schemas.Token)
def login(userDetail: OAuth2PasswordRequestForm = Depends(), db: Session = Depends(get_db)):
    # **************************
# to run this we need python-multipart package.
    # **************************
    # it has only 2 things:
    # username - basically whatever user sends it stores it in username. 
    # password
    # so we need to compare email with username
    # fetch user
    user = db.query(models.User).filter(models.User.email == userDetail.username).first()
    # verifying user
    if not user:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Invalid Credentials")

    # verify password
    if not utils.verify_pass(userDetail.password, user.password):
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Invalid Credentials")

    # convert to token
    access_token = oauth2.create_token(data={'user_id': user.id})
    return {"access_token": access_token, "token_type": "bearer"}