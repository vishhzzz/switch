from app.schemas import authLogin
from sqlalchemy.orm import Session
from fastapi import Response, status, HTTPException, Depends, APIRouter
from typing import List
from app.database import get_db
from app import models, utils, oauth2

router = APIRouter(
    # prefix= "/posts", #not needed right now
    tags=["Authentication"]
)

# since user is going to provide details for login, it makes more sense to have a defined schema.

@router.post('/login')
def login(userDetail: authLogin, db: Session=Depends(get_db)):
    # we will first verify that person with that email exists in DB.
    user = db.query(models.User).filter(models.User.email == userDetail.email).first()

    if not user:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Invalid Credentials.")

    # verifying passwords
    if not utils.verify_pass(userDetail.password, user.password):
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Invalid Credentials.")

    # user verified
    # create and return token
    # return {"detail": "User Verified Successfully."}

    access_token = oauth2.create_token(data = {'user_id': user.id})
    return {"access_token": access_token, "token_type": "bearer"}