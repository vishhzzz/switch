from pydantic import BaseModel, EmailStr
 #creating API schema.

from datetime import datetime

from typing import Optional, Literal

# from pydantic.types import conint

# API schema - class
# class Post(BaseModel):
#     title: str
#     content: str
#     published: bool = True
#     # rating: Optional[int] = None



# There are various way to create schema class
# 1. schemas for every operation - Create, Update.
# 2. We can also create one base model and then inherit into others.


# hm ise aise isiliey bdl rhe h kyunki ab hm response ko bhi structure and systematic bnaenge isliey hm uska ek seperate model bnaenge and wo base s milta jhulta hoga.

# ise upr kia h taki postResponse m koi dikkat na ho.
class UserCreate(BaseModel):
    email: EmailStr
    password: str

class UserResponse(BaseModel):
    email: EmailStr
    id: int
    created_at: datetime


class PostBase(BaseModel):
    title: str
    content: str
    published: bool = True
    # rating: Optional[int] = None

class PostCreate(PostBase):
    # user_id: int. -- we could have passed it here then creating post error would have been resolved. otherwise we already have user info in every route we can extract from there.
    pass
# it simply means that we are inheriting everything from PostBase and have nothing of its own.



# Pydantic Schema model ---> for tackling/controling Response
class PostResponse(PostBase):
    id: int
    created_at: datetime
    user_id: int

    # defining User info
    user: UserResponse #agr maine ise abhi chalaya to namerror aaega because UserResponse nitche defined h, to m ab use upr move kr rha hu.

    # after defining a response schema, we can simply add one param inside route called response model.


    # we dont need to add -     

    # model_config = ConfigDict(from_attributes=True)
    # here because Fastapi jb response model s response validate krta h to khud s from_attributes=True lga deta h 
    # iska kaam kya h ?
    # simply tell Pydantic Model to read the data even if its not a dict., but an ORM model

# for vote
class PostOut(BaseModel):
    Post: PostResponse
    votes: int


# Authentication
class authLogin(BaseModel):
    email: EmailStr
    password: str

class Token(BaseModel):
    access_token: str
    token_type: str

class TokenData(BaseModel):
    id: Optional[int] = None


class Votes(BaseModel):
    post_id: int
    # In python, position after : is for type hint. Thus waha type hint hona chahiye jaise int, str, but conint(le=1) ek expression/function call h
    # vote_dir: conint(le=1) #although it will also include negative numbers.
    # another way
    vote_dir: Literal[0, 1] # iska mtlb sirf 0 aur 1 allowed h