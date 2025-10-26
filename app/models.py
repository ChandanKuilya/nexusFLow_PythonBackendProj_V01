from sqlalchemy import Boolean, Column, Integer, String
from .database import Base

class User(Base):
    """
    SQLAlchemy model for the 'users' table.
    This class defines the table schema.
    """
    __tablename__ = "users"

    id = Column(Integer, primary_key=True, index=True)
    email = Column(String, unique=True, index=True, nullable=False)
    hashed_password = Column(String, nullable=False)
    is_active = Column(Boolean, default=True)

    # In a real app, you'd add relationships here, e.g.:
    # items = relationship("Item", back_populates="owner")
