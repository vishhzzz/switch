from jose import jwt, JWTError
from datetime import datetime, timedelta

# Secret Key
# Algorithm
# Expiration Time

SECRET_KEY = "0dcdfhbdfbiufbak7482busdbfaiubyeb2974budbfywe829"
ALGORITHM = "HS256"
ACCESS_TOKEN_EXPIRE_MINUTES = 30 #minutes

def create_token(data: dict):
    to_encode = data.copy()
    expire = datetime.now() + timedelta(minutes=ACCESS_TOKEN_EXPIRE_MINUTES)
    to_encode.update({"exp": expire})
    jwt_token = jwt.encode(to_encode, SECRET_KEY, algorithm=ALGORITHM)
    return jwt_token
