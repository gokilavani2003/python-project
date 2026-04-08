from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker, declarative_base
from sqlalchemy.exc import OperationalError
import os
import time

DATABASE_URL = os.environ.get(
    "DATABASE_URL", 
    "postgresql://postgres:password@postgres:5432/customer_db"
)

engine = create_engine(DATABASE_URL)
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

Base = declarative_base()

def wait_for_db():
    max_retries = 10
    delay = 5
    for i in range(max_retries):
        try:
            with engine.connect() as conn:
                print("Database connection successful.")
                return
        except Exception as e:
            print(f"Database connection failed. Retrying in {delay} seconds... ({i+1}/{max_retries})")
            time.sleep(delay)
    raise Exception("Could not connect to the database after maximum retries.")

def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()
