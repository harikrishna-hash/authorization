from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker, declarative_base
from dotenv import load_dotenv
import os

load_dotenv()  

DB_HOST = os.getenv("DB_HOST")
DB_USER = os.getenv("DB_USER")
DB_PASSWORD = os.getenv("DB_PASSWORD")
DB_NAME = os.getenv("DB_NAME")

# DATABASE_URL = f"mysql+pymysql://root@localhost:3306/fastapi_auth"
DATABASE_URL = f"mysql+pymysql://{DB_USER}@{DB_HOST}:3306/{DB_NAME}"

engine = create_engine(DATABASE_URL)    

SessionLocal = sessionmaker(bind=engine, autoflush=False, autocommit=False)

Base = declarative_base()

def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

print(DB_HOST, DB_USER, DB_PASSWORD, DB_NAME)