from datetime import datetime
from typing import Optional
from sqlmodel import Field, SQLModel

class User(SQLModel, table=True):
    id: Optional[int] = Field(default=None, primary_key=True)
    username: str = Field(index=True, unique=True)
    password_hash: str

class Comment(SQLModel, table=True):
    id: Optional[int] = Field(default=None, primary_key=True)
    content: str
    user_id: int = Field(foreign_key="user.id")
    username: str # Denormalized for easier display
    created_at: datetime = Field(default_factory=datetime.utcnow)
    status: str = Field(default="approved") # approved, pending

class Message(SQLModel, table=True):
    id: Optional[int] = Field(default=None, primary_key=True)
    sender_contact: str
    content: str
    status: str = Field(default="unread") # unread, read, replied
    created_at: datetime = Field(default_factory=datetime.utcnow)
