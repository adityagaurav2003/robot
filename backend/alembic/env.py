

from logging.config import fileConfig
import os
import sys
from pathlib import Path
from importlib import import_module

from alembic import context
from sqlalchemy import engine_from_config, pool

ROOT_DIR = Path(__file__).resolve().parents[2]         
sys.path.append(str(ROOT_DIR))                          

config = context.config
if config.config_file_name:
    fileConfig(config.config_file_name)


from backend.app.models.base import Base  

for module_path in (
    "backend.app.models.device",
    "backend.app.models.metric",
    "backend.app.models.telemetry",
):
    import_module(module_path)

target_metadata = Base.metadata           

DATABASE_URL = os.getenv("DATABASE_URL")              
if not DATABASE_URL:
    raise RuntimeError("DATABASE_URL env var not set")

sync_url = DATABASE_URL.replace("+asyncpg", "")
config.set_main_option("sqlalchemy.url", sync_url)

def run_migrations_offline() -> None:
    """Generate SQL without an active DB connection."""
    context.configure(
        url=sync_url,
        target_metadata=target_metadata,
        literal_binds=True,
        dialect_opts={"paramstyle": "named"},
        compare_type=True,
    )
    with context.begin_transaction():
        context.run_migrations()


def run_migrations_online() -> None:
    """Run migrations with a live connection."""
    connectable = engine_from_config(
        config.get_section(config.config_ini_section, {}),
        prefix="sqlalchemy.",         
        poolclass=pool.NullPool,
    )

    with connectable.connect() as connection:
        context.configure(
            connection=connection,
            target_metadata=target_metadata,
            compare_type=True,
        )
        with context.begin_transaction():
            context.run_migrations()


if context.is_offline_mode():
    run_migrations_offline()
else:
    run_migrations_online()
