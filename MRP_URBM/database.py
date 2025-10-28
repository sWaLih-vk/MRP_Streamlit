from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

# Replace with your MySQL credentials
DB_USER = "root"
DB_PASSWORD = "2255"
DB_HOST = "127.0.0.1"
DB_NAME = "mrp_db"

DATABASE_URL = f"mysql+pymysql://{DB_USER}:{DB_PASSWORD}@{DB_HOST}/{DB_NAME}"

engine = create_engine(DATABASE_URL, echo=False)
SessionLocal = sessionmaker(bind=engine)

