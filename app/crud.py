from sqlalchemy.orm import Session
from . import models, schemas
import logging 

# Password hashing warning (we'll fix this soon)
def get_password_hash(password: str) -> str:
    logging.warning("PASSWORD HASHING IS NOT IMPLEMENTED. STORING PLAINTEXT.")
    return f"PLAINTEXT__{password}"

def get_user_by_email(db: Session, email: str) -> models.User | None:
    """
    Fetch a single user from the DB by their email.
    """
    return db.query(models.User).filter(models.User.email == email).first()

# --- NEW FUNCTION FOR SPRINT 2 ---
def get_user(db: Session, user_id: int) -> models.User | None:
    """
    Fetch a single user from the DB by their primary key ID.
    """
    return db.query(models.User).filter(models.User.id == user_id).first()
# --- END NEW FUNCTION ---

def create_user(db: Session, user: schemas.UserCreate) -> models.User:
    """
    Create a new user record in the database.
    """
    hashed_password = get_password_hash(user.password)
    
    db_user = models.User(
        email=user.email, 
        hashed_password=hashed_password,
        is_active=True
    )
    
    db.add(db_user)
    db.commit()
    db.refresh(db_user)
    return db_user

