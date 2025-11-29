from fastapi import FastAPI
from pydantic import BaseModel, Field ,EmailStr
from typing import Literal

app = FastAPI()

class SignUp(BaseModel):
    name: str = Field(..., description="Name of the user")
    email: EmailStr = Field(..., description="Email of the user")
    password: str = Field(..., min_length=8, description="Password of the user")
    department: Literal["IT", "HR", "Engineering"] = Field(..., description="Choose a department")

class Login(BaseModel):
    email: EmailStr = Field(..., description="Email of the user")
    password: str = Field(..., min_length=8)

@app.post("/signup")
def sign_up(data: SignUp):
    return{
        "name": data.name,
        "email": data.email,
        "department": data.department
    }


@app.post("/login")
def login(data: Login):
    return {"messafe": "You are logged in successfully", "username":data.email}


