from collections.abc import Sequence

from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from database.models.movies import Genre, Movie, Star
from database.repositories.movies import MovieRepository
from schemas.movies import MovieSortBy
from services.base import BaseCRUDService


class MovieService(BaseCRUDService[Movie]):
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
    ) -> tuple[Sequence[Movie], int]:
        conditions = []
        if genre_id is not None:
            conditions.append(Movie.genres.any(Genre.id == genre_id))
        if star_id is not None:
            conditions.append(Movie.stars.any(Star.id == star_id))
        if year_from is not None:
            conditions.append(Movie.year >= year_from)

        column = getattr(Movie, sort_by.value) if sort_by is not None else Movie.id
        order = column.desc() if descending else column.asc()

        movies = await self._repo.paginate(
            *conditions,
            order_by=order,
            limit=per_page,
            offset=(page - 1) * per_page,
            options=[selectinload(Movie.genres)],
        )
        total = await self._repo.count(*conditions)
        return movies, total
