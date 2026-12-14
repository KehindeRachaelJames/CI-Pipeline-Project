import os
from sqlalchemy import create_engine
from sqlalchemy.orm import declarative_base, sessionmaker
URL=os.getenv("DATABASE_URL","sqlite:///./pipelinehub.db")
engine=create_engine(URL,pool_pre_ping=True,connect_args={"check_same_thread":False} if URL.startswith("sqlite") else {})
Session=sessionmaker(bind=engine,autoflush=False,autocommit=False)
Base=declarative_base()
def get_db():
    db=Session()
    try:
        yield db
    finally:
        db.close()
