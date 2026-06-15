from typing import List

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from social_media_api.app.database import get_db
from social_media_api.app.models import Hashtag, Post
from social_media_api.app.routers.posts import _post_to_out
from social_media_api.app.schemas import HashtagOut, PostOut

router = APIRouter(prefix="/hashtags", tags=["Hashtags"])


@router.get("", response_model=List[HashtagOut])
async def list_hashtags(db: AsyncSession = Depends(get_db)):
    """List every hashtag that has ever been used."""
    result = await db.execute(select(Hashtag).order_by(Hashtag.tag.asc()))
    return result.scalars().all()


@router.get("/{tag}/posts", response_model=List[PostOut])
async def posts_by_hashtag(tag: str, db: AsyncSession = Depends(get_db)):
    """Find all posts tagged with a given hashtag (search/discovery feature)."""
    clean_tag = tag.strip().lstrip("#").lower()
    result = await db.execute(select(Hashtag).where(Hashtag.tag == clean_tag))
    hashtag = result.scalar_one_or_none()
    if not hashtag:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Hashtag not found")

    result = await db.execute(
        select(Post)
        .options(
            selectinload(Post.owner),
            selectinload(Post.likes),
            selectinload(Post.comments),
            selectinload(Post.hashtags),
        )
        .join(Post.hashtags)
        .where(Hashtag.id == hashtag.id)
        .order_by(Post.created_at.desc())
    )
    posts = result.unique().scalars().all()
    return [_post_to_out(p) for p in posts]
