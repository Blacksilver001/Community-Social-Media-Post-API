from typing import List

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy import select, func
from sqlalchemy.ext.asyncio import AsyncSession

from social_media_api.app.auth import get_current_user
from social_media_api.app.database import get_db
from social_media_api.app.models import User, Follow
from social_media_api.app.schemas import UserOut, UserUpdate, UserPublic, FollowOut

router = APIRouter(prefix="/users", tags=["Users"])


@router.get("/me", response_model=UserOut)
async def read_own_profile(current_user: User = Depends(get_current_user)):
    """Return the profile of the currently authenticated user."""
    return current_user


@router.put("/me", response_model=UserOut)
async def update_own_profile(
    payload: UserUpdate,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    """Update the bio/full name of the currently authenticated user."""
    for field, value in payload.model_dump(exclude_unset=True).items():
        setattr(current_user, field, value)
    db.add(current_user)
    await db.commit()
    await db.refresh(current_user)
    return current_user


@router.get("", response_model=List[UserOut])
async def list_users(skip: int = 0, limit: int = 20, db: AsyncSession = Depends(get_db)):
    """Paginated list of all users."""
    result = await db.execute(select(User).offset(skip).limit(limit))
    return result.scalars().all()


@router.get("/{user_id}", response_model=UserOut)
async def get_user(user_id: int, db: AsyncSession = Depends(get_db)):
    user = await db.get(User, user_id)
    if not user:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="User not found")
    return user


# ---------------------------------------------------------------------------
# Follow system
# ---------------------------------------------------------------------------
@router.post("/{user_id}/follow", response_model=FollowOut, status_code=status.HTTP_201_CREATED)
async def follow_user(
    user_id: int,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    """Start following another user."""
    if user_id == current_user.id:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="You cannot follow yourself")

    target = await db.get(User, user_id)
    if not target:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="User not found")

    existing = await db.execute(
        select(Follow).where(Follow.follower_id == current_user.id, Follow.followed_id == user_id)
    )
    if existing.scalar_one_or_none():
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Already following this user")

    follow = Follow(follower_id=current_user.id, followed_id=user_id)
    db.add(follow)
    await db.commit()
    await db.refresh(follow)
    return follow


@router.delete("/{user_id}/follow", status_code=status.HTTP_204_NO_CONTENT)
async def unfollow_user(
    user_id: int,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    """Stop following a user."""
    result = await db.execute(
        select(Follow).where(Follow.follower_id == current_user.id, Follow.followed_id == user_id)
    )
    follow = result.scalar_one_or_none()
    if not follow:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="You are not following this user")

    await db.delete(follow)
    await db.commit()


@router.get("/{user_id}/followers", response_model=List[UserPublic])
async def list_followers(user_id: int, db: AsyncSession = Depends(get_db)):
    """List users who follow the given user."""
    result = await db.execute(
        select(User).join(Follow, Follow.follower_id == User.id).where(Follow.followed_id == user_id)
    )
    return result.scalars().all()


@router.get("/{user_id}/following", response_model=List[UserPublic])
async def list_following(user_id: int, db: AsyncSession = Depends(get_db)):
    """List users that the given user follows."""
    result = await db.execute(
        select(User).join(Follow, Follow.followed_id == User.id).where(Follow.follower_id == user_id)
    )
    return result.scalars().all()
