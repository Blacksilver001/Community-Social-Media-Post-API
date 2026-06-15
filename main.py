from contextlib import asynccontextmanager

from fastapi import FastAPI

from social_media_api.app.database import init_db
from social_media_api.app.routers import auth, users, posts, comments, likes, hashtags


@asynccontextmanager
async def lifespan(app: FastAPI):
    # Create database tables on startup (async I/O-bound task).
    await init_db()
    yield


app = FastAPI(
    title="Community Social Media Post API",
    description=(
        "A FastAPI-based social media platform for posts, comments, likes, "
        "hashtags, and follows. Built as a digital public good aligned with "
        "SDG 9 (Industry, Innovation & Infrastructure) — providing open, "
        "reusable infrastructure that any Sierra Leonean community, school, "
        "or youth group can deploy to build their own social platform."
    ),
    version="1.0.0",
    lifespan=lifespan,
    license_info={"name": "MIT License", "url": "https://opensource.org/licenses/MIT"},
)

app.include_router(auth.router)
app.include_router(users.router)
app.include_router(posts.router)
app.include_router(comments.router)
app.include_router(likes.router)
app.include_router(hashtags.router)


@app.get("/", tags=["Root"])
async def root():
    """Health-check / welcome endpoint."""
    return {
        "message": "Welcome to the Community Social Media Post API",
        "docs": "/docs",
        "redoc": "/redoc",
    }
