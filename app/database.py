from sqlalchemy import create_engine
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker
from .config import settings  # <-- IMPORT FROM NEW CONFIG
import time
import logging

# Set up logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Read the DATABASE_URL from the central settings object
SQLALCHEMY_DATABASE_URL = settings.DATABASE_URL

# (The rest of this file is identical to Sprint 0/1)

# Retry logic for database connection
MAX_RETRIES = 5
RETRY_DELAY = 5

for attempt in range(MAX_RETRIES):
    try:
        engine = create_engine(SQLALCHEMY_DATABASE_URL)
        with engine.connect() as connection:
            logger.info("Database connection successful!")
            break
            
    except Exception as e:
        logger.warning(f"Database connection attempt {attempt + 1} failed: {e}")
        if attempt + 1 == MAX_RETRIES:
            logger.error("Could not connect to the database. Exiting.")
            raise
        logger.info(f"Retrying in {RETRY_DELAY} seconds...")
        time.sleep(RETRY_DELAY)

SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
Base = declarative_base()

def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

