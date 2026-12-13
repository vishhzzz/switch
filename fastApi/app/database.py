from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker, declarative_base
import psycopg
import time

SQLALCHEMY_DATABASE_URL = "postgresql://postgres:vishal@localhost:5432/postsDb"

# engine is the 1 solely responsible for communicating with DB.
engine = create_engine(SQLALCHEMY_DATABASE_URL)

# for actual talking with DB, we need a session
SessionLocal = sessionmaker(autoflush=False, bind=engine, autocommit=False)

Base = declarative_base() #creates a parent class for all your table models.

# dependency
def get_db():
    db = SessionLocal()

    try:
        yield db
    finally:
        db.close()


# adding this part here, this is for reference purpose.

# we will do DB operations here and it is very likely that these operations may fail.
# Thus, using try catch for safer side.
# while True:
#     try:
#         # connecting to DB via connect
#         # right now, this is very bad practise for keeping things like this, we will use environment variable to store sensitive data perfectly.
#         conn = psycopg.connect(host="localhost",
#             dbname="fastapi",
#             user='postgres',
#             password='vishal',
#         )

#         # opening cursor to perform DB operations
#         cur = conn.cursor()
#         print("connecting to DB succeeded !!!")
#         break

#     except Exception as error:
#         print(f"Connecting to DB failed, error: {error}")

#         # before retrying, we would like to wait for few seconds.
#         time.sleep(2) #will sleep for 2 seconds.
