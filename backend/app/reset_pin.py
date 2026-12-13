"""Choose a new PIN when the old one is forgotten.

    uv run python -m app.reset_pin          your real data
    uv run python -m app.reset_pin --test   the test data

Whoever can run this can already read the database, so it asks for no proof.
"""

import os
import sys
from getpass import getpass

from sqlalchemy.orm import Session

from app.core.auth import service
from app.core.config import database_path
from app.core.db import get_engine


def main() -> int:
    if "--test" not in sys.argv[1:]:
        os.environ["JHUB_ENV"] = "real"
    path = database_path()
    if not path.exists():
        print("There is no PIN yet. Open JCentic Hub to choose one.")
        return 1

    print(f"Database: {path}")
    pin = getpass("New PIN: ")
    if not service.MIN_PIN_LENGTH <= len(pin) <= service.MAX_PIN_LENGTH:
        print(f"Use at least {service.MIN_PIN_LENGTH} characters.")
        return 1
    if getpass("New PIN again: ") != pin:
        print("The two PINs are not the same.")
        return 1

    with Session(get_engine()) as session:
        try:
            service.reset_pin(session, pin)
        except service.NotSetUp:
            print("There is no PIN yet. Open JCentic Hub to choose one.")
            return 1
    print("PIN changed. Every open tab is signed out.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
