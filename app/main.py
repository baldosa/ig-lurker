import asyncio
import logging
import sys
from app.config import settings
from app.core.client import IGClient
from app.core.archiver import Archiver
from app.database.session import AsyncSessionLocal

# Configure Logging
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(name)s: %(message)s",
    stream=sys.stdout
)
logger = logging.getLogger("ig_archiver")

async def main():
    # 1. Initialize Instagram Client
    ig_wrapper = IGClient()
    client = ig_wrapper.login()

    if not settings.TARGET_THREAD_ID:
        logger.warning("No TARGET_THREAD_ID set. Use ig_wrapper.get_thread_ids() to find it.")
        return

    logger.info("Starting Archive Loop...")

    while True:
        try:
            async with AsyncSessionLocal() as db:
                archiver = Archiver(client, db)
                
                logger.info(f"Syncing thread {settings.TARGET_THREAD_ID}...")
                await archiver.sync_thread(settings.TARGET_THREAD_ID)
                
            logger.info("Sync successful. Waiting 1 hour for next update.")
            await asyncio.sleep(3600)  # Sleep for 1 hour
            
        except Exception as e:
            logger.error(f"Error during sync loop: {e}")
            await asyncio.sleep(60)  # Wait a bit before retrying on error

if __name__ == "__main__":
    try:
        asyncio.run(main())
    except KeyboardInterrupt:
        logger.info("Archiver stopped by user.")