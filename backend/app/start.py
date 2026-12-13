"""Starts JHub on the real data. Windows runs this at login, with no window.

By hand: uv run python -m app.start
"""

import os
import sys

PORT = 8000


def serve() -> None:
    import uvicorn

    from app.core.startup import update_database
    from app.main import create_app

    update_database()
    uvicorn.run(
        create_app(docs=False),
        host="127.0.0.1",
        port=PORT,
        # The log file is already set up.
        log_config=None,
        access_log=False,
    )


def main() -> None:
    os.environ["JHUB_ENV"] = "real"
    # Without a window there is nowhere to print to. These stay open for as
    # long as JHub runs, so there is no block to close them after.
    sys.stdout = sys.stdout or open(os.devnull, "w")  # noqa: SIM115
    sys.stderr = sys.stderr or open(os.devnull, "w")  # noqa: SIM115

    from app.core.config import get_data_dir
    from app.core.startup import keep_running, log_to_file

    log_to_file(get_data_dir() / "jhub.log")
    keep_running(serve)


if __name__ == "__main__":
    main()
