from fastapi import FastAPI, HTTPException, status
from models.user import SignUp, User, Login
from datetime import datetime, timezone, timedelta
import uuid
from passlib.context import CryptContext
from jose import jwt, JWTError
from fastapi.security import OAuth2PasswordBearer
from fastapi import Depends
from fastapi import Security


fake_user_db = {}

app = FastAPI()

SECRET_KEY = "s;kfdj094ljsknweroutwe09nfsslk"
ALGORITHM = "HS256"
ACCESS_TOKEN_EXPIRE_MINUTES = 60

oauth2_scheme = OAuth2PasswordBearer(tokenUrl="/login")
def get_current_user(token: str = Depends(oauth2_scheme)) -> User:
    credentials_exception = HTTPException(
        status_code=401,
        detail="Could not validate credentils",
        headers={"WWW-Authenticate": "Bearer"},
    )

    try:
        # Decode token -> extract payload
        payload = jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])
        email = str = payload.get("sub")
        if email is None:
            raise credentials_exception

    except JWTError:
        raise credentials_exception

    # Fetch user record using email
    record = fake_user_db.get(email)
    if record is None:
        raise credentials_exception

    return record["user"]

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


def require_roles(required_roles: list[str]):
    def role_checker(current_user: User = Depends(get_current_user)):
        user_roles = current_user.roles

        # For C-level if user has this role grant access to all the docs
        if "C-LEVEL_EMPLOYEE" in user_roles:
            return current_user
            
        # Check if user has at least one required role
        if not any(role in user_roles for role in required_roles):
            raise HTTPException(
                status_code=403,
                detail="You do not have permission to access this resource"
            )
        
        return current_user

    return role_checker



@app.get("/me", response_model=User)
def read_me(current_user: User = Depends(get_current_user)):
    return current_user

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
            status_code=status.HTTP_401_UNAUTHORIZED,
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
        "roles": user.roles
    }
    access_token = create_access_token(token_data)

    return {
        "access_token": access_token,
        "token_type": "bearer"
    }
    


from fastapi import Body

@app.post("/debug_decode_token")
def debug_decode_token(token: str = Body(..., embed=True)):
    try:
        decoded = jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])
        return {"decoded": decoded}
    except JWTError as e:
        raise HTTPException (
        status_code = 401,
        detail=f"invalid token: {str(e)}"
        )



@app.get("/finance-only")
def finance_only(current_user: User = Depends(require_roles(["FINANCE_EMPLOYEE"]))):
    return {"message": "welcome Finance Team", "user": current_user.email}

@app.get("/hr-only")
def hr_only(current_user: User = Depends(require_roles(["HR_EMPLOYEE"]))):
    return {"message": "Welcome HR Team",
            "user": current_user.email
    }

@app.get("/marketing-only")
def marketing_only(current_user: User = Depends(require_roles(["MARKETING_EMPLOYEE"]))):
    return {
        "message": "Welcome marketing Team",
        "user": current_user.email
    }

@app.get("/engineering-only")
def engineering_only(current_user: User = Depends(require_roles(["ENGINEERING_EMPLOYEE"]))):
    return {
        "message": "Welcom engineering team",
        "user": current_user.email
    }

@app.get("/c-level-only")
def clevel_only(current_user: User = Depends(require_roles(["C-LEVEL_EMPLOYEE"]))):
    return {
        "message": "Welcome C-Level Executives",
        "user": current_user.email
    }