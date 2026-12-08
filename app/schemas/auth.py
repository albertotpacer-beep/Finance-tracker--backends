"""Request and response schemas for authentication."""

from pydantic import BaseModel, ConfigDict, EmailStr, Field


class LoginRequest(BaseModel):
    # Email address associated with the account.
    email: EmailStr
    # Plain-text password supplied for sign-in; do not return it in responses.
    password: str = Field(min_length=1, max_length=128)


class LoginResponse(BaseModel):
    # Authentication token issued after successful sign-in.
    access_token: str
    # Token type, normally "bearer".
    token_type: str = "bearer"


class RegisterRequest(BaseModel):
    # Unique username for the new account.
    username: str = Field(min_length=1, max_length=50)
    # Email address for sign-in and account contact.
    email: EmailStr
    # Password to be securely hashed before it is stored.
    password: str = Field(min_length=8, max_length=128)
    # Display name shown in the profile.
    full_name: str = Field(min_length=1, max_length=120)
    # Initials shown in the user's avatar.
    initials: str = Field(min_length=1, max_length=8)


class RegisterResponse(BaseModel):
    # Database identifier for the created account.
    id: int
    # Username selected for the account.
    username: str
    # Email address associated with the account.
    email: EmailStr

    model_config = ConfigDict(from_attributes=True)
