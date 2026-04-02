# IG lurker
📸 Instagram Group Chat Archiver
A self-hosted, Python tool designed to monitor and archive Instagram group conversations into a database. It captures messages, reactions, and media metadata (like Reels) using instagrapi.

### Setup Instructions
1. Copy .env.example to .env and edit it
```bash
IG_USERNAME=your_username
IG_PASSWORD=your_password
DATABASE_URL=postgresql+asyncpg://user:password@db:5432/ig_archive
IG_SESSION_PATH=/app/session.json
TARGET_THREAD_ID=012345678
AMOUNT_TO_ARCHIVE=20

```
2. Run the containers
```bash
docker-compose build
```