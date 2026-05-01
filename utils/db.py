from sqlalchemy.orm import declarative_base , sessionmaker
from sqlalchemy import create_engine
import os


db_url = os.getenv("DATABASE_URL" , "sqlite:///Matrimonial.db")

Base = declarative_base()

engine = create_engine(db_url, connect_args={"check_same_thread": False})

SessionLocal  = sessionmaker(bind=engine)

def get_db():
    db=SessionLocal()
    try:
        yield db
    finally:
        db.close()    
