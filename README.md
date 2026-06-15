# Community Social Media Post API

A FastAPI-based REST API for a social media platform — built for **PROG315
Object-Oriented Programming 2** (Limkokwing University of Creative Technology,
Sierra Leone).

## Features

- **Users**: registration, login (OAuth2 + JWT), profile view/edit
- **Posts**: full CRUD, hashtag tagging
- **Comments**: add, edit, delete, list per post
- **Likes**: like/unlike a post, list who liked a post
- **Follows**: follow/unfollow users, list followers/following
- **Hashtags**: browse all tags, search posts by hashtag
- Role-based access control (`user` / `admin`)
- Async/await throughout (async SQLAlchemy + aiosqlite/asyncpg)
- Auto-generated docs at `/docs` (Swagger) and `/redoc` (ReDoc)

## SDG Alignment — SDG 9: Industry, Innovation & Infrastructure

This project is built as a **digital public good**: an open-source,
self-hostable, reusable backend that any community group, youth organisation,
school, or small business in Sierra Leone can deploy to run their own social
platform — without paying license fees or depending on foreign-owned
infrastructure. By following industry-standard REST conventions, OAuth2/JWT
security, and clear documentation, the project demonstrates how local
developers can build and extend professional-grade software infrastructure,
directly supporting SDG 9's goal of fostering innovation and resilient,
inclusive technological infrastructure.

## Project Structure

```
social_media_api/
├── app/
│   ├── main.py            # FastAPI app, startup, router registration
│   ├── config.py          # Settings loaded from .env
│   ├── database.py         # Async engine, session, get_db dependency
│   ├── models.py          # SQLAlchemy ORM models
│   ├── schemas.py          # Pydantic request/response schemas
│   ├── auth.py             # Password hashing, JWT, current-user dependencies
│   └── routers/
│       ├── auth.py         # /auth/register, /auth/login
│       ├── users.py        # /users, follow/unfollow
│       ├── posts.py        # /posts CRUD, hashtag search
│       ├── comments.py     # /posts/{id}/comments, /comments/{id}
│       ├── likes.py        # /posts/{id}/likes
│       └── hashtags.py      # /hashtags, /hashtags/{tag}/posts
├── requirements.txt
├── .env.example            # copy to .env and fill in real values
├── .gitignore
└── LICENSE                  # MIT
```

## Setup & Running Locally

1. **Clone and enter the project**
   ```bash
   git clone <your-repo-url>
   cd social_media_api
   ```

2. **Create a virtual environment and install dependencies**
   ```bash
   python -m venv venv
   source venv/bin/activate   # on Windows: venv\Scripts\activate
   pip install -r requirements.txt
   ```

3. **Configure environment variables**
   ```bash
   cp .env.example .env
   # Edit .env: set SECRET_KEY to a random string,
   # and DATABASE_URL (SQLite works out of the box for dev)
   ```

4. **Run the server**
   ```bash
   uvicorn app.main:app --reload
   ```
   Tables are created automatically on startup.

5. **Open the docs**
   - Swagger UI: http://127.0.0.1:8000/docs
   - ReDoc: http://127.0.0.1:8000/redoc

## Switching to PostgreSQL

In `.env`, set:
```
DATABASE_URL=postgresql+asyncpg://<username>:<password>@<host>:5432/<database_name>
```
No code changes needed — SQLAlchemy's async engine handles both drivers.

## Authentication Workflow

1. `POST /auth/register` — create an account (username, email, password)
2. `POST /auth/login` — send `username` + `password` as form data, receive a
   JWT `access_token`
3. Click **Authorize** in `/docs` and paste the token (or send
   `Authorization: Bearer <token>` header) to access protected endpoints

## API Workflow Example

```
1. Register a user           → POST /auth/register
2. Log in                     → POST /auth/login
3. Create a post with tags    → POST /posts  {"content": "...", "hashtags": ["sierraleone", "tech"]}
4. Comment on the post        → POST /posts/{id}/comments
5. Like the post               → POST /posts/{id}/likes
6. Follow the author          → POST /users/{id}/follow
7. Discover posts by tag       → GET /hashtags/sierraleone/posts
```

## Contribution Workflow (GitHub)

- Each member works on a feature branch (e.g. `feature/likes-endpoint`)
- Open a Pull Request for review before merging to `main`
- Use GitHub Issues to track tasks assigned to each member
- Add the course lecturer as a repository collaborator

## License

This project is licensed under the **MIT License** — see [LICENSE](LICENSE).
