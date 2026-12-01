from passlib.context import CryptContext

pwd_context = CryptContext(schemes=["bcrypt"], deprecated='auto')
# telling passlib about default hashing algo - which is bcrypt

def hash(password:str):
    return pwd_context.hash(password)

# will calculate hash and then verify it for us.
def verify_pass(user_password:str, password:str):
    return pwd_context.verify(user_password, password)