from fastapi import FastAPI, HTTPException, status
from models.user import SignUp, User, Login
from datetime import datetime, timezone, timedelta
import uuid
from passlib.context import CryptContext
from jose import jwt, JWTError


fake_user_db = {}

app = FastAPI()

SECRET_KEY = "s;kfdj094ljsknweroutwe09nfsslk"
ALGORITHM = "HS256"
ACCESS_TOKEN_EXPIRE_MINUTES = 60

def create_access_token(data: dict, expire_delta: timedelta | None = None):
    """
    data: dict with the user info (email, roles, department)
    expires_delta: how long the token should be valid
    """

    to_encode = data.copy()
    expire = datetime.utcnow() + (expire_delta or timedelta(minutes=ACCESS_TOKEN_EXPIRE_MINUTES))
    to_encode.update({"exp": expire}) 

    encoded_jwt = jwt.encode(to_encode, SECRET_KEY, algorithm=ALGORITHM)
    return encoded_jwt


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
    record = fake_user_db.get(user_login.email)
    if record is None:
        raise HTTPException(
            status_code=status.HTTP_401_NOT_FOUND,
            detail=f"User with {user_login.email} not found "    
        )

    user: User = record["user"]
    stored_hash: str = record["hashed_password"]
    verified_password = verify_password(user_login.password, stored_hash)
    
    if not verified_password:
        raise HTTPException(
            status_code= status.HTTP_401_UNAUTHORIZED,
            detail="password is incorrect"
        )

    token_data = {
        "sub": user.email,
        "user_id": user.id,
        "department": user.department,
        "role": user.roles
    }
    access_token = create_access_token(token_data)

    return {
        "access_token": access_token,
        "token_type": "bearer"
    }
    


