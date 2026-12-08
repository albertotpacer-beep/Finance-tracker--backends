from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy import or_, select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.api.dependencies import get_current_user
from app.core.config import get_settings
from app.db.session import get_db
from app.core.security import create_access_token, hash_password, verify_password
from app.schemas.auth import LoginRequest, LoginResponse, RegisterRequest, RegisterResponse
from app.models.user import User
from app.schemas.profile import ProfileRead

router = APIRouter(prefix="/auth", tags=["Authentication"])


@router.post(
    "/register",
    response_model=RegisterResponse,
    status_code=status.HTTP_201_CREATED,
    summary="Register a user",
    description="Create an account. The password is securely hashed before it is stored.",
    responses={409: {"description": "Email address or username is already registered"}},
)
def register_post(
    user: RegisterRequest,
    db: Session = Depends(get_db),
) -> User:
    """Create a user account and return its public account details."""
    email = str(user.email).lower()
    username = user.username.strip()
    existing_user = db.scalar(
        select(User).where(
            or_(User.email == email, User.username == username)
        )
    )
    if existing_user:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="Email or username is already registered",
        )

    new_user = User(
        email=email,
        username=username,
        password_hash=hash_password(user.password),
        full_name=user.full_name.strip(),
        initials=user.initials.strip(),
    )
    db.add(new_user)
    try:
        db.commit()
    except IntegrityError as exc:
        db.rollback()
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="Email or username is already registered",
        ) from exc
    db.refresh(new_user)
    return new_user


@router.post(
    "/login",
    response_model=LoginResponse,
    summary="Log in",
    description="Verify account credentials and return a signed bearer access token.",
    responses={
        401: {"description": "Email or password is incorrect"},
        503: {"description": "Authentication is not configured on the server"},
    },
)
def login_post(
    user: LoginRequest,
    db: Session = Depends(get_db),
) -> LoginResponse:
    """Verify credentials and issue an access token for an active account."""
    email = str(user.email).lower()
    existing_user = db.scalar(select(User).where(User.email == email))
    if (
        existing_user is None
        or not existing_user.is_active
        or not verify_password(user.password, existing_user.password_hash)
    ):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Incorrect email or password",
            headers={"WWW-Authenticate": "Bearer"},
        )

    try:
        settings = get_settings()
    except RuntimeError as exc:
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail="Authentication is not configured on the server",
        ) from exc
    if not settings.auth_secret_key:
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail="Authentication is not configured on the server",
        )

    return LoginResponse(access_token=create_access_token(existing_user.id))


@router.get(
    "/me",
    response_model=ProfileRead,
    summary="Get the current user",
    description="Return the authenticated user's public profile using a bearer access token.",
    responses={
        401: {"description": "Access token is missing, invalid, expired, or belongs to an inactive user"},
        503: {"description": "Authentication is not configured on the server"},
    },
)
def get_current_user_endpoint(
    current_user: User = Depends(get_current_user),
) -> User:
    """Return the active user identified by the bearer access token."""
    return current_user