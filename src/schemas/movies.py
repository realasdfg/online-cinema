from decimal import Decimal
from enum import Enum
from uuid import UUID

from pydantic import BaseModel, ConfigDict


class MovieListItemSchema(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    uuid: UUID
    name: str
    year: int
    time: int
    imdb: float
    meta_score: float | None
    price: Decimal | None


class MovieSortBy(str, Enum):
    imdb = "imdb"
    year = "year"
    name = "name"
    votes = "votes"
    price = "price"
