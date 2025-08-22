import os
import sys
from logging.config import fileConfig

from sqlalchemy import engine_from_config
from sqlalchemy import pool

from alembic import context

# --- START: CHANGES YOU NEED TO ADD/MODIFY ---

# 1. Add your project's base directory to Python's system path.
# This allows Python to find and import modules like 'app.models'.
# 'os.getcwd()' gets the current working directory, which should be your project root.
sys.path.append(os.getcwd())

# 2. Import SQLModel and all your specific model classes.
# This tells Alembic where your database table definitions are.
# Since your models are in 'app/models.py', we import them from there.
from app.models import SQLModel, User, Chat, Message # <-- Ensure you import all your SQLModel classes here!

# --- END: CHANGES YOU NEED TO ADD/MODIFY ---


# this is the Alembic Config object, which provides
# access to the values within the .ini file in use.
config = context.config

# Interpret the config file for Python logging.
# This line sets up loggers basically.
if config.config_file_name is not None:
    fileConfig(config.config_file_name)

# add your model's MetaData object here
# for 'autogenerate' support
# from myapp import Base
# target_metadata = Base.metadata
# --- START: CHANGES YOU NEED TO ADD/MODIFY ---

# 3. Tell Alembic to use SQLModel's metadata.
# This is how Alembic knows what your current Python-defined schema looks like.
target_metadata = SQLModel.metadata # <-- This line is crucial for SQLModel!

# --- END: CHANGES YOU NEED TO ADD/MODIFY ---


# other values from the config, defined by the needs of env.py,
# can be acquired:
# my_important_option = config.get_main_option("my_important_option")
# ... etc.

def run_migrations_offline() -> None:
    """Run migrations in 'offline' mode.

    This configures the context with just a URL
    and not an Engine, though an Engine is still required
    here.  By skipping the Engine creation we don't even connect
    to the database.

    Calls to context.execute() here emit the given string to the
    script output.

    """
    url = config.get_main_option("sqlalchemy.url")
    context.configure(
        url=url,
        target_metadata=target_metadata,
        literal_binds=True,
        dialect_opts={"paramstyle": "named"},
    )

    with context.begin_transaction():
        context.run_migrations()


def run_migrations_online() -> None:
    """Run migrations in 'online' mode.

    In this scenario we need to create an Engine
    and associate a connection with the context.

    """
    connectable = engine_from_config(
        config.get_section(config.config_ini_section, {}),
        prefix="sqlalchemy.",
        poolclass=pool.NullPool,
    )

    with connectable.connect() as connection:
        context.configure(
            connection=connection, target_metadata=target_metadata
        )

        with context.begin_transaction():
            context.run_migrations()

if context.is_offline_mode():
    run_migrations_offline()
else:
    run_migrations_online()
