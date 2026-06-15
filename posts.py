from typing import List, Optional

from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from social_media_api.app.auth import get_current_user
from social_media_api.app.database import get_db
from social_media_api.app.models import Post, Hashtag, User, post_hashtags
from social_media_api.app.schemas import PostCreate, PostUpdate, PostOut

router = APIRouter(prefix="/posts", tags=["Posts"])


def _post_to_out(post: Post) -> PostOut:
    """Build the response schema, including computed like/comment counts."""
    return PostOut(
        id=post.id,
        content=post.content,
        image_url=post.image_url,
        owner=post.owner,
        created_at=post.created_at,
        updated_at=post.updated_at,
        like_count=len(post.likes),
        comment_count=len(post.comments),
        hashtags=post.hashtags,
    )


async def _resolve_hashtags(db: AsyncSession, tags: Optional[List[str]]) -> List[Hashtag]:
    """Get-or-create Hashtag rows for a list of tag strings (case-insensitive, no '#')."""
    if not tags:
        return []
    resolved = []
    for raw in tags:
        tag = raw.strip().lstrip("#").lower()
        if not tag:
            continue
        result = await db.execute(select(Hashtag).where(Hashtag.tag == tag))
        hashtag = result.scalar_one_or_none()
        if not hashtag:
            hashtag = Hashtag(tag=tag)
            db.add(hashtag)
            await db.flush()  # assign an id without committing yet
        resolved.append(hashtag)
    return resolved


def _post_query():
    """Base SELECT with relationships eagerly loaded to avoid N+1 queries."""
    return select(Post).options(
        selectinload(Post.owner),
        selectinload(Post.likes),
        selectinload(Post.comments),
        selectinload(Post.hashtags),
    )


@router.post("", response_model=PostOut, status_code=status.HTTP_201_CREATED)
async def create_post(
    payload: PostCreate,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    """Create a new post, optionally tagging it with hashtags."""
    hashtags = await _resolve_hashtags(db, payload.hashtags)

    post = Post(content=payload.content, image_url=payload.image_url, owner_id=current_user.id)
    post.hashtags = hashtags
    db.add(post)
    await db.commit()

    result = await db.execute(_post_query().where(Post.id == post.id))
    post = result.scalar_one()
    return _post_to_out(post)


@router.get("", response_model=List[PostOut])
async def list_posts(
    skip: int = 0,
    limit: int = 20,
    hashtag: Optional[str] = Query(None, description="Filter posts by hashtag (without '#')"),
    owner_id: Optional[int] = Query(None, description="Filter posts by author user id"),
    db: AsyncSession = Depends(get_db),
):
    """
    List posts with pagination. Supports searching/filtering by hashtag or author,
    e.g. GET /posts?hashtag=fastapi or GET /posts?owner_id=3
    """
    query = _post_query().order_by(Post.created_at.desc())

    if hashtag:
        query = query.join(Post.hashtags).where(Hashtag.tag == hashtag.strip().lstrip("#").lower())
    if owner_id:
        query = query.where(Post.owner_id == owner_id)

    query = query.offset(skip).limit(limit)
    result = await db.execute(query)
    posts = result.unique().scalars().all()
    return [_post_to_out(p) for p in posts]


@router.get("/{post_id}", response_model=PostOut)
async def get_post(post_id: int, db: AsyncSession = Depends(get_db)):
    result = await db.execute(_post_query().where(Post.id == post_id))
    post = result.unique().scalar_one_or_none()
    if not post:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Post not found")
    return _post_to_out(post)


@router.put("/{post_id}", response_model=PostOut)
async def update_post(
    post_id: int,
    payload: PostUpdate,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    """Update a post. Only the owner (or an admin) may edit it."""
    result = await db.execute(_post_query().where(Post.id == post_id))
    post = result.unique().scalar_one_or_none()
    if not post:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Post not found")

    if post.owner_id != current_user.id and current_user.role != "admin":
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Not allowed to edit this post")

    data = payload.model_dump(exclude_unset=True)
    if "hashtags" in data:
        post.hashtags = await _resolve_hashtags(db, data.pop("hashtags"))
    for field, value in data.items():
        setattr(post, field, value)

    db.add(post)
    await db.commit()

    result = await db.execute(_post_query().where(Post.id == post_id))
    post = result.unique().scalar_one()
    return _post_to_out(post)


@router.delete("/{post_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_post(
    post_id: int,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    """Delete a post. Only the owner (or an admin) may delete it."""
    post = await db.get(Post, post_id)
    if not post:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Post not found")

    if post.owner_id != current_user.id and current_user.role != "admin":
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Not allowed to delete this post")

    await db.delete(post)
    await db.commit()
