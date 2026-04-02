import json
import pathlib
import logging
from instagrapi import Client
from app.config import settings

logger = logging.getLogger(__name__)

class IGClient:
    def __init__(self):
        self.cl = Client()
        self.session_file = pathlib.Path(settings.IG_SESSION_PATH)

    def login(self):
        """Handles session-based login to avoid constant re-authentication."""
        try:
            if self.session_file.exists():
                logger.info("Loading session from file...")
            
                self.cl = Client(json.load(open(self.session_file)))

                logger.info(f"Successfully logged in as {settings.IG_USERNAME}")
                return self.cl
            else:
                logger.info("No session file found. Performing fresh login...")
                self.cl.login(settings.IG_USERNAME, settings.IG_PASSWORD)
                # Save session for future use
                self.cl.dump_settings(self.session_file)
                logger.info(f"Successfully logged in as {settings.IG_USERNAME}")
                return self.cl
        except Exception as e:
            logger.error(f"Login failed: {e}")
            # If session is invalid, try fresh login
            if self.session_file.exists():
                self.session_file.unlink()
            return self.cl.login(settings.IG_USERNAME, settings.IG_PASSWORD)

    def get_thread_ids(self):
        """Utility to help you find your group chat ID."""
        threads = self.cl.direct_threads(20)
        print("\n--- Your Recent Direct Threads ---")
        for t in threads:
            print(f"ID: {t.id} | Name: {t.thread_title}")
        print("----------------------------------\n")