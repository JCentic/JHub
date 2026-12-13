from pydantic import BaseModel


class ProfileReply(BaseModel):
    """The id changes when a picture is replaced. Empty means none was chosen."""

    picture: int | None
    cover: int | None
