from fastapi import FastAPI, HTTPException, status
from models.user import SignUp, Login

fake_user_db = {}

app = FastAPI()

@app.post("/signup")
def sign_up(user_input: SignUp):
    if user_input.email in fake_user_db:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="User with this email already exists"
            )
    
    role_name = f"{user_input.department.upper()}_EMPLOYEE"

    fake_user_db[user_input.email] = {
        "name":user_input.name,
        "user_id": user_input.id,
        "password": user_input.password,
        "email":user_input.email,
        "department":user_input.department,
        "roles":[role_name],
        "created_at": user_input.created_at
    }

    print(fake_user_db)
    return{
        "message": f"user {user_input.email} created successfully",
        "name":user_input.name,
        "email":user_input.email,
        "department":user_input.department,
        "roles":[role_name],
        "created_at": user_input.created_at
    }


@app.post("/login")
def login(data: Login):
    return {"message": "You are logged in successfully", "username":data.email}


