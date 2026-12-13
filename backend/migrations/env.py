from logging.config import fileConfig

from alembic import context

import app.core.auth.models  # noqa: F401  (loads the login tables)
import app.core.files.models  # noqa: F401  (loads the file table)
import app.core.reminders.models  # noqa: F401  (loads the sent reminders)
import app.core.settings.models  # noqa: F401  (loads the settings table)
import app.core.xp.models  # noqa: F401  (loads the XP table)
from app.core.config import database_path
from app.core.db import Base, create_db_engine
from app.modules import MODULES  # noqa: F401  (loads every tool's tables)

# JHub sets up its own log when it updates the database at start.
if context.config.config_file_name is not None and context.config.attributes.get(
    "configure_logger", True
):
    fileConfig(context.config.config_file_name, disable_existing_loggers=False)


def run_migrations() -> None:
    # Batch mode rebuilds a table by dropping the old one. With foreign keys on,
    # that fails or deletes related rows, so they are off while migrating.
    engine = create_db_engine(database_path(), foreign_keys=False)
    with engine.connect() as connection:
        context.configure(
            connection=connection,
            target_metadata=Base.metadata,
            render_as_batch=True,
        )
        with context.begin_transaction():
            context.run_migrations()
    engine.dispose()


run_migrations()
