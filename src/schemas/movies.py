from decimal import Decimal
from enum import Enum
from uuid import UUID

from pydantic import BaseModel, ConfigDict, Field


class NamedEntitySchema(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    name: str


class MovieListItemSchema(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    uuid: UUID
    name: str
    year: int
    time: int
    imdb: float
    meta_score: float | None = None
    price: Decimal | None = None


class MovieDetailSchema(MovieListItemSchema):
    votes: int
    gross: float | None = None
    description: str
    certification: NamedEntitySchema
    stars: list[NamedEntitySchema]
    genres: list[NamedEntitySchema]
    directors: list[NamedEntitySchema]


class MovieSortBy(str, Enum):
    imdb = "imdb"
    year = "year"
    name = "name"
    votes = "votes"
    price = "price"


class MovieFilters(BaseModel):
    q: str | None = Field(None, min_length=2, max_length=100)
    genre_id: int | None = None
    star_id: int | None = None
    year_from: int | None = None
    year_to: int | None = None
