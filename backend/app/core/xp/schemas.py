from pydantic import BaseModel


class XpReply(BaseModel):
    total: int
    level: int
    into_level: int
    level_size: int
    left_today: int
