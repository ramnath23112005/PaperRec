from fastapi import APIRouter, Depends, HTTPException, status

from app.schemas.user import UserCreate, UserResponse, LoginRequest, TokenResponse
from app.utils.dependencies import get_user_service
from app.services.user_service import UserService
from app.utils.auth import create_access_token, get_current_user
from app.models.user import User

router = APIRouter(prefix="/api/auth", tags=["Authentication"])


@router.post("/register", response_model=TokenResponse, status_code=status.HTTP_201_CREATED)
async def register(data: UserCreate, user_service: UserService = Depends(get_user_service)):
    try:
        user = user_service.create_user(
            email=data.email,
            username=data.username,
            password=data.password,
            full_name=data.full_name,
            affiliation=data.affiliation,
            research_interests=data.research_interests,
        )
    except ValueError as e:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(e))

    token = create_access_token(str(user.id), user.username)
    return TokenResponse(access_token=token, user=UserResponse.model_validate(user))


@router.post("/login", response_model=TokenResponse)
async def login(data: LoginRequest, user_service: UserService = Depends(get_user_service)):
    user = user_service.authenticate(username=data.username, password=data.password)
    if not user:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid credentials",
        )
    token = create_access_token(str(user.id), user.username)
    return TokenResponse(access_token=token, user=UserResponse.model_validate(user))


@router.get("/me", response_model=UserResponse)
async def get_me(current_user: User = Depends(get_current_user)):
    return UserResponse.model_validate(current_user)
