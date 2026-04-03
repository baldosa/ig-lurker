import asyncio
import logging
from datetime import datetime
from sqlalchemy.dialects.postgresql import insert
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select

from app.database.models import Thread, User, Message, Reaction
from app.config import settings
logger = logging.getLogger(__name__)

class Archiver:
    def __init__(self, client, db_session: AsyncSession):
        self.cl = client  # The instagrapi client
        self.db = db_session

    async def sync_thread(self, thread_id: str):
        """Main entry point to sync a specific group chat."""
        # 1. Fetch thread details from Instagram
        logger.info(f"Fetching thread info for thread_id: {thread_id}")
        thread_info = self.cl.direct_thread(thread_id, amount=settings.AMOUNT_TO_ARCHIVE)
        # 2. Ensure Thread and Users exist in DB
        logger.info(f"Upserting thread and users for thread_id: {thread_id}")
        await self._upsert_thread_and_users(thread_info)

        # 3. Process Messages
        logger.info(f"Processing messages for thread_id: {thread_id}")
        for item in thread_info.messages:
            await self._process_message(thread_id, item)
        
        await self.db.commit()
        logger.info(f"Sync complete for thread: {thread_info.thread_title}")

    async def _upsert_thread_and_users(self, thread_info):
        # Upsert Thread
        stmt = insert(Thread).values(
            id=thread_info.id,
            name=thread_info.thread_title,
            last_archived_at=datetime.now()
        ).on_conflict_do_update(
            index_elements=['id'],
            set_={"name": thread_info.thread_title, "last_archived_at": datetime.now()}
        )
        await self.db.execute(stmt)

        # add logged user to the participants
        logged_user = self.cl.user_info_by_username(settings.IG_USERNAME)

        users = [
            {
                'id': logged_user.pk,
                'username': logged_user.username,
                'full_name': logged_user.full_name
            }
        ]
        for u in thread_info.users:
            users.append({
                'id': u.pk,
                'username': u.username,
                'full_name': u.full_name
            })
        # Upsert Users (participants)
        for user in users:
            u_stmt = insert(User).values(
                id=user['id'],
                username=user['username'],
                full_name=user['full_name']
            ).on_conflict_do_update(
                index_elements=['id'],
                set_={"username": user['username'], "full_name": user['full_name']}
            )
            await self.db.execute(u_stmt)

    async def _process_message(self, thread_id, item):
        """Maps an instagrapi DirectMessage to the PostgreSQL model."""
        # 1. checks if message already exists
        result = await self.db.execute(
            select(Message).filter(Message.id == item.id)
        )
        existing_msg = result.scalar_one_or_none()
        # 2 if it does, only updates reactions
        if existing_msg:
            logger.info(f"Skipping update for existing message: {item.id}, checking reactions")
            await self._process_reactions(item)
            return
        # 3. if not, proccess message, especially reels in the xma_share
        metadata = {}
        if item.xma_share:
            metadata = await self.gen_reel_metadata(item.xma_share)

        # Prepare Message Insert
        new_msg = Message(
            id=item.id,
            thread_id=thread_id,
            user_id=item.user_id,
            timestamp=item.timestamp,
            text=item.text or "",
            item_type=item.item_type,
            reply_to_id=getattr(item, 'reply_to_item_id', None),
            metadata_json=metadata
        )
        self.db.add(new_msg)
        await self._process_reactions(item)


    async def _process_reactions(self, item):
        if not item.reactions:
            return
            
        for reaction in item.reactions.emojis:
            react_stmt = insert(Reaction).values(
                message_id=item.id,
                user_id=str(reaction.sender_id),
                emoji=reaction.emoji
            ).on_conflict_do_update(
                index_elements=['message_id', 'user_id'],
                set_={"emoji": reaction.emoji}
            )
            await self.db.execute(react_stmt)

    async def gen_reel_metadata(self, xma_share):
        try:
            video_pk = self.cl.media_pk_from_url(str(xma_share.video_url))
            video = self.cl.media_info(video_pk)
            return {
                'video_url': str(xma_share.video_url),
                'title': xma_share.title,
                'video_id': video_pk,
                'duration': video.video_duration,
            }
        except Exception as e:
            logger.error(f"Unable to process xma_share, error {e}")
