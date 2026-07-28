from __future__ import annotations

from fastapi import APIRouter, Depends, HTTPException

from ..models import LoginRequest, RegisterRequest, TokenResponse
from ..security import create_access_token, get_current_user, hash_password, verify_password
from ..storage import get_store

router = APIRouter(prefix="/auth", tags=["auth"])


@router.post("/register", response_model=TokenResponse, status_code=201)
def register(body: RegisterRequest) -> TokenResponse:
    store = get_store()
    created = store.create_user(body.email.lower(), hash_password(body.password))
    if not created:
        raise HTTPException(status_code=409, detail="Email already registered")
    return TokenResponse(access_token=create_access_token(body.email.lower()), email=body.email.lower())


@router.post("/login", response_model=TokenResponse)
def login(body: LoginRequest) -> TokenResponse:
    store = get_store()
    user = store.get_user(body.email.lower())
    if user is None or not verify_password(body.password, user["password_hash"]):
        raise HTTPException(status_code=401, detail="Invalid email or password")
    return TokenResponse(access_token=create_access_token(user["email"]), email=user["email"])


@router.get("/me")
def me(email: str = Depends(get_current_user)) -> dict:
    return {"email": email}
