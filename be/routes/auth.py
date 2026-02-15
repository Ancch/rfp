from fastapi import APIRouter, HTTPException
from models import UserSignup, UserSignin, TokenResponse
from db import users_collection
from utils import hash_password, verify_password, create_access_token

router = APIRouter(prefix="/auth", tags=["auth"])

@router.post("/signup", response_model=TokenResponse)
async def signup(user: UserSignup):
    existing = users_collection.find_one({"username": user.username})
    if existing:
        raise HTTPException(status_code=500, detail="Username is taken")
    hashed = hash_password(user.password)
    result = users_collection.insert_one({"username": user.username, "password": hashed})
    token = create_access_token({"id": str(result.inserted_id)})
    return {"message": "User created", "token": token, "username": user.username}

@router.post("/signin", response_model=TokenResponse)
async def signin(user: UserSignin):
    db_user = users_collection.find_one({"username": user.username})
    if not db_user:
        raise HTTPException(status_code=404, detail="User not found")
    if not verify_password(user.password, db_user["password"]):
        raise HTTPException(status_code=401, detail="Invalid credentials")
    token = create_access_token({"id": str(db_user["_id"])})
    return {"message": "User logged in", "token": token, "username": user.username}