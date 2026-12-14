import os
from datetime import datetime,timedelta,timezone
from jose import jwt,JWTError
from passlib.context import CryptContext
from fastapi import Depends,HTTPException
from fastapi.security import OAuth2PasswordBearer
from sqlalchemy.orm import Session
from .db import get_db
from .models import User
SECRET=os.getenv("JWT_SECRET","unsafe-dev-secret-change-this")
pwd=CryptContext(schemes=["bcrypt"],deprecated="auto")
oauth=OAuth2PasswordBearer(tokenUrl="/api/auth/login")
def hash_password(p): return pwd.hash(p)
def verify_password(p,h): return pwd.verify(p,h)
def token_for(email):
    exp=datetime.now(timezone.utc)+timedelta(minutes=int(os.getenv("JWT_EXPIRE_MINUTES","720")))
    return jwt.encode({"sub":email,"exp":exp},SECRET,algorithm="HS256")
def current_user(token:str=Depends(oauth),db:Session=Depends(get_db)):
    try:
        email=jwt.decode(token,SECRET,algorithms=["HS256"]).get("sub")
    except JWTError:
        email=None
    user=db.query(User).filter(User.email==email).first() if email else None
    if not user:
        raise HTTPException(401,"Invalid or expired session")
    return user
