# DB Integration

from fastapi import FastAPI, Depends
from fastapi.middleware.cors import CORSMiddleware
from app.database import engine, get_db
from app import models
from sqlalchemy.orm import Session
from app.routers import posts, users, auth, votes
from app.config import settings

# NOTE: if i do something like this -- import app.database.engine
# then it creates a variable called app in my file which points to the package
# Later app = FastAPI() overwrites it.

# commenting this ---> ab ye kaam alembic s krwana h
# agr ye rhega to alembic k bina yhi start kr dega/create kr dega tables.

# models.Base.metadata.create_all(bind=engine) # Create every table defined in my models in the DB, if it doesn't already exists.
# models ---> models.py file
# .Base  ---> the Base class from database.py, which models.py imported.
# .metadata ---> registry inside Base that records every class inheriting from it.
# .create_all(...) ---> Turns everything in that registry into CREATE TABLE SQL and runs it.
# bind=engine ---> whcih DB to run it on.

# create_all ---> creates the table only if its not already been created.

# here dot simply represents the file go through i.e., go inside models and get Base and so on...

# we need to pass a path param in path operations or api endpoints.
# Session = Depends(get_db) --> will create dependency.
# going to create session for us to our DB, we can perform some operations and then close it once the request is done.

# As it is a path param embedded in path operations, we can repeat that process for every single one of our path operations.

app = FastAPI()
# origins = [*] -> every single domain. good for public apis.
origins = ["https://www.google.com"]
app.add_middleware(
    CORSMiddleware,
    allow_origins=origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# have moved Pydantic/Schema model to a seperate file.

# moving pycopg code to db, we can even delete that as it is useless now as we r using SQLAlchemy.


# acting DB
# my_posts = [{'title': "title1", 'content': "content1", 'id': 1}, {'title': "title2", 'content': "content2", 'id': 2}]

app.include_router(posts.router)
app.include_router(users.router)
app.include_router(auth.router)
app.include_router(votes.router)

print(settings.database_username)

@app.get("/")
async def root():
    '''
    Hello World.
    '''
    return {"message": "Hello World"}


# just a demo route.
@app.get('/sqlalchemy')
def test_posts(db: Session = Depends(get_db)):
    # will use query method in order to get to the relevant table
    all_posts = db.query(models.Post).all() # as right now it is for test purpose, we need to see whole table (all rows), we'll use all
    return {"data": all_posts}

# NOTE how simple it is  - just get hold of db which knows about creating session, then tap into query method, specify which table/model in terms of python. and then specify the type of action u need to perform.
# This query object just performing SQL. It abstracts all the SQL away.



# --------------------------------------
