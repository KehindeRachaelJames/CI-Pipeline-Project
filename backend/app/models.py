from datetime import datetime, timezone
from sqlalchemy import Column,Integer,String,DateTime,Text,ForeignKey
from .db import Base
class User(Base):
    __tablename__="users"
    id=Column(Integer,primary_key=True)
    email=Column(String(255),unique=True,index=True,nullable=False)
    password_hash=Column(String(255),nullable=False)
    created_at=Column(DateTime(timezone=True),default=lambda:datetime.now(timezone.utc))
class Audit(Base):
    __tablename__="audit"
    id=Column(Integer,primary_key=True)
    user_id=Column(Integer,ForeignKey("users.id"),nullable=False)
    action=Column(String(100),nullable=False)
    detail=Column(Text,default="")
    created_at=Column(DateTime(timezone=True),default=lambda:datetime.now(timezone.utc))
