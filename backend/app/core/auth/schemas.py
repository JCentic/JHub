from pydantic import BaseModel, Field

from app.core.auth.service import MAX_PIN_LENGTH, MIN_PIN_LENGTH


class NewPin(BaseModel):
    pin: str = Field(min_length=MIN_PIN_LENGTH, max_length=MAX_PIN_LENGTH)


class Pin(BaseModel):
    pin: str = Field(min_length=1, max_length=MAX_PIN_LENGTH)


class PinChange(BaseModel):
    current_pin: str = Field(min_length=1, max_length=MAX_PIN_LENGTH)
    new_pin: str = Field(min_length=MIN_PIN_LENGTH, max_length=MAX_PIN_LENGTH)


class TokenReply(BaseModel):
    token: str


class Status(BaseModel):
    set_up: bool
