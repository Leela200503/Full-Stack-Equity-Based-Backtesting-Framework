from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker, declarative_base
import os
from dotenv import load_dotenv

load_dotenv()

# MySQL Database URL. Ensure you have created a database named 'backtesting'
# Format: mysql+pymysql://user:password@host:port/database
# Example: mysql+pymysql://root:password@localhost:3306/backtesting

SQLALCHEMY_DATABASE_URL = os.getenv("DATABASE_URL", "mysql+pymysql://root:Leela%402005@localhost:3306/backtesting")

try:
    engine = create_engine(SQLALCHEMY_DATABASE_URL)
    SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
    Base = declarative_base()
except Exception as e:
    print(f"Error connecting to database: {e}")
    # Fallback to sqlite if mysql is not available (for demonstration/fallback purposes)
    engine = create_engine("sqlite:///./backtesting.db", connect_args={"check_same_thread": False})
    SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
    Base = declarative_base()

def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()
