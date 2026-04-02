
import asyncio
from logging.config import fileConfig
from sqlalchemy import pool
from sqlalchemy.engine import Connection
from sqlalchemy.ext.asyncio import async_engine_from_config
from alembic import context

# --- ADD THIS IMPORT ---
from app.config import settings
from app.database.base import target_metadata

config = context.config

# --- FORCE THE URL HERE ---
# This overrides the dummy 'sqlalchemy.url' in alembic.ini
section = config.get_section(config.config_ini_section, {})
section["sqlalchemy.url"] = settings.DATABASE_URL

if config.config_file_name is not None:
    fileConfig(config.config_file_name)

# ... (rest of the file remains the same)
def do_run_migrations(connection):
    context.configure(connection=connection, target_metadata=target_metadata)

    with context.begin_transaction():
        context.run_migrations()

async def run_migrations_online():
    """Run migrations in 'online' mode."""
    
    # Get the config section
    configuration = config.get_section(config.config_ini_section)
    # Ensure the URL is set from our Pydantic settings
    configuration["sqlalchemy.url"] = settings.DATABASE_URL

    connectable = async_engine_from_config(
        configuration,
        prefix="sqlalchemy.",
        poolclass=pool.NullPool,
    )

    async with connectable.connect() as connection:
        # THIS IS THE CRITICAL LINE: 
        # It runs the synchronous 'do_run_migrations' inside the async connection
        await connection.run_sync(do_run_migrations)

    await connectable.dispose()

if context.is_offline_mode():
    run_migrations_offline()
else:
    # This triggers the async loop
    asyncio.run(run_migrations_online())