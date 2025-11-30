from pydantic import BaseModel, Field, EmailStr
from typing import Literal
from datetime import datetime
import uuid



class SignUp(BaseModel):
    name: str = Field(..., description="Name of the user")
    email: EmailStr = Field(..., description="Email of the user")
    password: str = Field(..., min_length=8, description="Password of the user")
    department: Literal["FINANCE", "MARKETING", "HR", "ENGINEERING", "C-LEVEL"] = Field(..., description="Choose a department")
    

class User(BaseModel):
    id: str 
    name: str = Field(..., description="Name of the user")
    email: EmailStr = Field(..., description="Email of the user")
    department: Literal["FINANCE", "MARKETING", "HR", "ENGINEERING", "C-LEVEL"] = Field(..., description="Choose a department")
    roles: list[str]
    created_at: datetime



class Login(BaseModel):
    email: EmailStr = Field(..., description="Email of the user")
    password: str = Field(..., min_length=8)
