from fastapi import FastAPI, HTTPException, status
from models.user import SignUp, User, Login
from datetime import datetime, timezone
import uuid
from passlib.context import CryptContext

fake_user_db = {}

app = FastAPI()


pwd_context = CryptContext(schemes=["bcrypt"], deprecated='auto')

def hash_password(password: str) -> str:
    return pwd_context.hash(password)

def verify_password(plain_password: str, hashed_password: str) -> bool:
    return pwd_context.verify(plain_password, hashed_password)



@app.post("/signup", response_model=User)
def sign_up(user_input:SignUp):
    if user_input.email in fake_user_db:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="User with this email already exists"
            )

    role_name = f"{user_input.department.upper()}_EMPLOYEE"
    user = User(
        id = str(uuid.uuid4()),
        name = user_input.name,
        email = user_input.email,
        department = user_input.department,
        roles = [role_name],
        created_at = datetime.now(timezone.utc)
    )

    hashed_pwd = hash_password(user_input.password)

    fake_user_db[user_input.email] = {
        "user": user,
        "hashed_password": hashed_pwd
    }

    print(fake_user_db)
    return user


@app.post("/login")
def login(user_login: Login):
    if user_login.email not in fake_user_db:
        raise HTTPException(
            status_code=status.HTTP_401_NOT_FOUND,
            detail=f"User with {user_login.email} not found "    
        )

    stored_hash = fake_user_db[user_login.email]["hashed_password"]
    verified_password = verify_password(user_login.password, stored_hash)
    
    if verified_password:
        return {"message": "user is authorized to access"}
    
    else:
        raise HTTPException(
            status_code= status.HTTP_401_UNAUTHORIZED,
            detail="password is incorrect"
        )
    


