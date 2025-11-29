from pydantic import BaseModel, Field, EmailStr
from typing import Literal
from datetime import datetime
import uuid


class SignUp(BaseModel):
    id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    name: str = Field(..., description="Name of the user")
    email: EmailStr = Field(..., description="Email of the user")
    password: str = Field(..., min_length=8, description="Password of the user")
    department: Literal["FINANCE", "MARKETING", "HR", "Engineering", "C-LEVEL"] = Field(..., description="Choose a department")
    created_at: datetime = Field(default_factory=datetime.utcnow) #utcnow is not a callable function 

class Login(BaseModel):
    email: EmailStr = Field(..., description="Email of the user")
    password: str = Field(..., min_length=8)
