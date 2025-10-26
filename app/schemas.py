from pydantic import BaseModel, EmailStr

# Pydantic models (schemas) define the shape of data for API requests/responses.
# They are separate from the SQLAlchemy models (which define the DB table).

# --- User Schemas ---

class UserBase(BaseModel):
    """
    Base schema for a User, containing common fields.
    """
    email: EmailStr

class UserCreate(UserBase):
    """
    Schema used when *creating* a new user.
    It expects a password, which we will hash before saving.
    """
    password: str

class User(UserBase):
    """
    Schema used when *reading* a user from the API.
    It includes fields that are safe to send to the client.
    We *never* send the hashed_password back.
    """
    id: int
    is_active: bool

    class Config:
        """
        Pydantic config to allow it to read data from ORM objects
        (i.e., read data from our SQLAlchemy 'User' model).
        """
        from_attributes = True
