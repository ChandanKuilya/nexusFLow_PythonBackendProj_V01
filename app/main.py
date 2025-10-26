import logging
import json
from fastapi import FastAPI, Depends, HTTPException
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse
from sqlalchemy.orm import Session
import redis

# Import all our modules
from . import crud, models, schemas, config
from .database import SessionLocal, engine, get_db
from .cache import get_redis

# --- Setup ---

# Set up logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Create an instance of the Settings class
settings = config.Settings()

# Create database tables
# This is a synchronous operation at startup.
try:
    models.Base.metadata.create_all(bind=engine)
    logger.info("Database tables created successfully (if they didn't exist).")
except Exception as e:
    logger.error(f"Error creating database tables: {e}")

# Create the FastAPI app instance
app = FastAPI(title="Advanced FastAPI Project")

# --- Event Handlers ---

@app.on_event("startup")
def on_startup():
    """
    Event handler for application startup.
    - Creates a database session to check the connection.
    - Pings Redis to check the connection.
    """
    logger.info("FastAPI application startup complete.")
    try:
        # Check database connection
        db = SessionLocal()
        db.execute("SELECT 1")
        db.close()
        logger.info("Database connection successful!")
    except Exception as e:
        logger.error(f"Database connection failed: {e}")

    try:
        # Check Redis connection
        r = get_redis()
        r.ping()
        logger.info("Successfully connected to Redis!")
    except Exception as e:
        logger.error(f"Redis connection failed: {e}")

# --- Static Files and Root Endpoint ---

# Mount the 'static' directory to serve frontend files
try:
    app.mount("/static", StaticFiles(directory="static"), name="static")
    logger.info("Serving static files from: static")
except RuntimeError:
    logger.warning("Static files directory not found or already mounted.")
except Exception as e:
    logger.error(f"Error mounting static files: {e}")


@app.get("/", include_in_schema=False)
async def read_index():
    """
    Serve the main index.html file from the 'static' directory.
    """
    return FileResponse('static/index.html')

# --- API Endpoints ---

@app.post("/users/", response_model=schemas.User, status_code=201)
def create_user(user: schemas.UserCreate, db: Session = Depends(get_db)):
    """
    Create a new user.
    - Hashes the password.
    - Saves the user to the database.
    - Returns the created user.
    """
    logger.info(f"Attempting to create user with email: {user.email}")
    
    # Check if user already exists
    db_user = crud.get_user_by_email(db, email=user.email)
    if db_user:
        logger.warning(f"User already exists with email: {user.email}")
        raise HTTPException(status_code=400, detail="Email already registered")
    
    # Create new user
    created_user = crud.create_user(db=db, user=user)
    
    logger.info(f"Successfully created user with ID: {created_user.id}")
    return created_user


# --- NEW ENDPOINT FOR SPRINT 2 ---
@app.get("/users/{user_id}", response_model=schemas.User)
def read_user(
    user_id: int, 
    db: Session = Depends(get_db),
    r: redis.Redis = Depends(get_redis)
):
    """
    Get a user by their ID.
    - Implements cache-aside logic.
    - Tries to fetch from Redis first.
    - If not in Redis, fetches from PostgreSQL and caches the result.
    """
    cache_key = f"user:{user_id}"
    
    # 1. Try to get from cache
    try:
        cached_user = r.get(cache_key)
        if cached_user:
            logger.info(f"Cache HIT for user ID: {user_id}")
            # Deserialize JSON string from cache back into a Pydantic model
            user_data = json.loads(cached_user)
            return schemas.User(**user_data)
    except Exception as e:
        logger.error(f"Redis GET failed: {e}. Falling back to database.")

    logger.info(f"Cache MISS for user ID: {user_id}")
    
    # 2. If cache miss, get from database
    db_user = crud.get_user(db, user_id=user_id)
    
    if db_user is None:
        logger.warning(f"User not found in database for ID: {user_id}")
        raise HTTPException(status_code=404, detail="User not found")

    # --- THIS IS THE FIX ---
    # 3. Convert SQLAlchemy model to Pydantic model
    # We must do this *before* caching and returning.
    try:
        pydantic_user = schemas.User.model_validate(db_user)
    except Exception as e:
        logger.error(f"Pydantic validation failed for user ID: {user_id}: {e}")
        raise HTTPException(status_code=500, detail="Error processing user data")
    # --- END OF FIX ---

    # 4. Store in cache for next time
    try:
        # Use the Pydantic model to dump JSON for the cache
        r.set(cache_key, pydantic_user.model_dump_json(), ex=300) # 5-minute expiry
        logger.info(f"Successfully cached data for user ID: {user_id}")
    except Exception as e:
        logger.error(f"Redis SET failed: {e}. Proceeding without caching.")

    # 5. Return the Pydantic model
    return pydantic_user

