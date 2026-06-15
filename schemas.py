from datetime import datetime
from typing import Optional, List

from pydantic import BaseModel, EmailStr, Field, ConfigDict


# ---------------------------------------------------------------------------
# User schemas
# ---------------------------------------------------------------------------
class UserCreate(BaseModel):
    username: str = Field(..., min_length=3, max_length=50, examples=["jane_doe"])
    email: EmailStr
    full_name: Optional[str] = Field(None, max_length=120)
    bio: Optional[str] = Field(None, max_length=255)
    password: str = Field(..., min_length=8, examples=["StrongPass123"])


class UserUpdate(BaseModel):
    full_name: Optional[str] = Field(None, max_length=120)
    bio: Optional[str] = Field(None, max_length=255)


class UserOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    username: str
    email: EmailStr
    full_name: Optional[str] = None
    bio: Optional[str] = None
    role: str
    is_active: bool
    created_at: datetime


class UserPublic(BaseModel):
    """Smaller profile view used when embedding the author in a post/comment."""
    model_config = ConfigDict(from_attributes=True)

    id: int
    username: str
    full_name: Optional[str] = None


# ---------------------------------------------------------------------------
# Auth schemas
# ---------------------------------------------------------------------------
class Token(BaseModel):
    access_token: str
    token_type: str = "bearer"


class TokenData(BaseModel):
    username: Optional[str] = None


# ---------------------------------------------------------------------------
# Hashtag schemas
# ---------------------------------------------------------------------------
class HashtagOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    tag: str


# ---------------------------------------------------------------------------
# Comment schemas
# ---------------------------------------------------------------------------
class CommentCreate(BaseModel):
    content: str = Field(..., min_length=1, max_length=500)


class CommentOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    content: str
    post_id: int
    owner: UserPublic
    created_at: datetime


# ---------------------------------------------------------------------------
# Post schemas
# ---------------------------------------------------------------------------
class PostCreate(BaseModel):
    content: str = Field(..., min_length=1, max_length=2000)
    image_url: Optional[str] = Field(None, max_length=255)
    hashtags: Optional[List[str]] = Field(
        default=None,
        description="List of hashtag words without '#', e.g. ['fastapi', 'sierraleone']",
    )


class PostUpdate(BaseModel):
    content: Optional[str] = Field(None, min_length=1, max_length=2000)
    image_url: Optional[str] = Field(None, max_length=255)
    hashtags: Optional[List[str]] = None


class PostOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    content: str
    image_url: Optional[str] = None
    owner: UserPublic
    created_at: datetime
    updated_at: datetime
    like_count: int = 0
    comment_count: int = 0
    hashtags: List[HashtagOut] = []


# ---------------------------------------------------------------------------
# Like schemas
# ---------------------------------------------------------------------------
class LikeOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    post_id: int
    user: UserPublic
    created_at: datetime


# ---------------------------------------------------------------------------
# Follow schemas
# ---------------------------------------------------------------------------
class FollowOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    follower: UserPublic
    followed: UserPublic
    created_at: datetime
