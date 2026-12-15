from collections.abc import Sequence

from sqlalchemy import or_
from sqlalchemy.ext.asyncio import AsyncSession

from database.models.movies import Director, Genre, Movie, Star
from database.repositories.movies import MovieRepository
from exceptions.base import EntityNotFoundError
from schemas.movies import MovieSortBy
from services.base import BaseService

SORT_COLUMNS = {item: getattr(Movie, item.value) for item in MovieSortBy}


def _escape_like(value: str) -> str:
    return value.replace("\\", "\\\\").replace("%", r"\%").replace("_", r"\_")


class MovieService(BaseService[Movie]):
    def __init__(self, session: AsyncSession) -> None:
        super().__init__(session, MovieRepository)

    async def list_movies(
        self,
        *,
        page: int,
        per_page: int,
        sort_by: MovieSortBy | None = None,
        descending: bool = True,
        genre_id: int | None = None,
        star_id: int | None = None,
        year_from: int | None = None,
        year_to: int | None = None,
        search: str | None = None,
    ) -> tuple[Sequence[Movie], int]:
        conditions = []
        if genre_id is not None:
            conditions.append(Movie.genres.any(Genre.id == genre_id))
        if star_id is not None:
            conditions.append(Movie.stars.any(Star.id == star_id))
        if year_from is not None:
            conditions.append(Movie.year >= year_from)
        if year_to is not None:
            conditions.append(Movie.year <= year_to)
        if search:
            pattern = f"%{_escape_like(search.strip())}%"
            conditions.append(
                or_(
                    Movie.name.ilike(pattern, escape="\\"),
                    Movie.description.ilike(pattern, escape="\\"),
                    Movie.stars.any(Star.name.ilike(pattern, escape="\\")),
                    Movie.directors.any(Director.name.ilike(pattern, escape="\\")),
                )
            )

        column = SORT_COLUMNS.get(sort_by, Movie.id)
        order = column.desc() if descending else column.asc()
        order = order.nulls_last()

        movies = await self._repo.paginate(
            *conditions,
            order_by=order,
            limit=per_page,
            offset=(page - 1) * per_page,
        )
        total = await self._repo.count(*conditions)
        return movies, total

    async def get_movie(self, movie_id: int) -> Movie:
        movie = await self._repo.get(Movie.id == movie_id)
        if movie is None:
            raise EntityNotFoundError("Movie", movie_id)
        return movie
