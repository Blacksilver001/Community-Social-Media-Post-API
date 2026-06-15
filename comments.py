from typing import List

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from social_media_api.app.auth import get_current_user
from social_media_api.app.database import get_db
from social_media_api.app.models import Comment, Post, User
from social_media_api.app.schemas import CommentCreate, CommentOut

router = APIRouter(tags=["Comments"])


@router.post("/posts/{post_id}/comments", response_model=CommentOut, status_code=status.HTTP_201_CREATED)
async def add_comment(
    post_id: int,
    payload: CommentCreate,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    """Add a comment to a post."""
    post = await db.get(Post, post_id)
    if not post:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Post not found")

    comment = Comment(content=payload.content, post_id=post_id, owner_id=current_user.id)
    db.add(comment)
    await db.commit()

    result = await db.execute(
        select(Comment).options(selectinload(Comment.owner)).where(Comment.id == comment.id)
    )
    return result.scalar_one()


@router.get("/posts/{post_id}/comments", response_model=List[CommentOut])
async def list_comments(post_id: int, skip: int = 0, limit: int = 50, db: AsyncSession = Depends(get_db)):
    """List comments on a post, oldest first."""
    post = await db.get(Post, post_id)
    if not post:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Post not found")

    result = await db.execute(
        select(Comment)
        .options(selectinload(Comment.owner))
        .where(Comment.post_id == post_id)
        .order_by(Comment.created_at.asc())
        .offset(skip)
        .limit(limit)
    )
    return result.scalars().all()


@router.put("/comments/{comment_id}", response_model=CommentOut)
async def update_comment(
    comment_id: int,
    payload: CommentCreate,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    """Edit a comment. Only the comment's author (or an admin) may edit it."""
    result = await db.execute(
        select(Comment).options(selectinload(Comment.owner)).where(Comment.id == comment_id)
    )
    comment = result.scalar_one_or_none()
    if not comment:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Comment not found")

    if comment.owner_id != current_user.id and current_user.role != "admin":
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Not allowed to edit this comment")

    comment.content = payload.content
    db.add(comment)
    await db.commit()
    await db.refresh(comment)
    return comment


@router.delete("/comments/{comment_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_comment(
    comment_id: int,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    """Delete a comment. Only the comment's author (or an admin) may delete it."""
    comment = await db.get(Comment, comment_id)
    if not comment:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Comment not found")

    if comment.owner_id != current_user.id and current_user.role != "admin":
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Not allowed to delete this comment")

    await db.delete(comment)
    await db.commit()
