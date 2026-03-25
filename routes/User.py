from fastapi import APIRouter, Depends, HTTPException
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from pydantic import BaseModel
from supabase import create_client, Client
from supabase.py import SupabaseError
from jose import jwt
from datetime import datetime, timedelta
from typing import List
from config import SUPABASE_URL, SUPABASE_KEY, JWT_SECRET

supabase_url: str = os.getenv("SUPABASE_URL", SUPABASE_URL)
supabase_key: str = os.getenv("SUPABASE_KEY", SUPABASE_KEY)
jwt_secret: str = os.getenv("JWT_SECRET", JWT_SECRET)

supabase: Client = create_client(supabase_url, supabase_key)

router = APIRouter()

class User(BaseModel):
    username: str
    password: str

class UserResponse(BaseModel):
    id: int
    username: str

@router.post("/register")
async def register(user: User):
    try:
        data = supabase.from_("users").insert([{"username": user.username, "password": user.password}]).execute()
        return {"message": "User created successfully"}
    except SupabaseError as e:
        raise HTTPException(status_code=400, detail=str(e))

@router.post("/login")
async def login(user: User):
    try:
        data = supabase.from_("users").select("id, username").eq("username", user.username).eq("password", user.password).execute()
        if not data.data:
            raise HTTPException(status_code=401, detail="Invalid username or password")
        user_id = data.data[0]["id"]
        user_username = data.data[0]["username"]
        access_token_expires = timedelta(minutes=30)
        access_token = jwt.encode(
            {"sub": user_id, "exp": datetime.utcnow() + access_token_expires},
            jwt_secret,
            algorithm="HS256",
        )
        return {"access_token": access_token, "token_type": "bearer"}
    except SupabaseError as e:
        raise HTTPException(status_code=400, detail=str(e))

@router.get("/users")
async def get_users(token: HTTPAuthorizationCredentials = Depends(HTTPBearer())):
    try:
        payload = jwt.decode(token.credentials, jwt_secret, algorithms=["HS256"])
        data = supabase.from_("users").select("id, username").execute()
        return [UserResponse(id=user["id"], username=user["username"]) for user in data.data]
    except jwt.ExpiredSignatureError:
        raise HTTPException(status_code=401, detail="Access token expired")
    except jwt.InvalidTokenError:
        raise HTTPException(status_code=401, detail="Invalid access token")
    except SupabaseError as e:
        raise HTTPException(status_code=400, detail=str(e))