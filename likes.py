from typing import List

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from social_media_api.app.auth import get_current_user
from social_media_api.app.database import get_db
from social_media_api.app.models import Like, Post, User
from social_media_api.app.schemas import LikeOut

router = APIRouter(prefix="/posts/{post_id}/likes", tags=["Likes"])


@router.post("", response_model=LikeOut, status_code=status.HTTP_201_CREATED)
async def like_post(
    post_id: int,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    """Like a post. A user can only like a given post once."""
    post = await db.get(Post, post_id)
    if not post:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Post not found")

    existing = await db.execute(
        select(Like).where(Like.post_id == post_id, Like.user_id == current_user.id)
    )
    if existing.scalar_one_or_none():
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="You already liked this post")

    like = Like(post_id=post_id, user_id=current_user.id)
    db.add(like)
    await db.commit()

    result = await db.execute(
        select(Like).options(selectinload(Like.user)).where(Like.id == like.id)
    )
    return result.scalar_one()


@router.delete("", status_code=status.HTTP_204_NO_CONTENT)
async def unlike_post(
    post_id: int,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    """Remove your like from a post."""
    result = await db.execute(
        select(Like).where(Like.post_id == post_id, Like.user_id == current_user.id)
    )
    like = result.scalar_one_or_none()
    if not like:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="You have not liked this post")

    await db.delete(like)
    await db.commit()


@router.get("", response_model=List[LikeOut])
async def list_likes(post_id: int, db: AsyncSession = Depends(get_db)):
    """List the users who liked a post."""
    post = await db.get(Post, post_id)
    if not post:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Post not found")

    result = await db.execute(
        select(Like).options(selectinload(Like.user)).where(Like.post_id == post_id)
    )
    return result.scalars().all()
