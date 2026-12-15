from fastapi import APIRouter, Depends

from dependencies.auth import CurrentUserDep
from dependencies.common import PaginationDep
from dependencies.services import MovieServiceDep
from schemas.common import PaginatedResponse
from schemas.movies import (
    MovieDetailSchema,
    MovieFilters,
    MovieListItemSchema,
    MovieSortBy,
)

router = APIRouter(prefix="/movies", tags=["movies"])


@router.get("")
async def get_movies(
    user: CurrentUserDep,
    pagination: PaginationDep,
    service: MovieServiceDep,
    sort_by: MovieSortBy | None = None,
    descending: bool = True,
    filters: MovieFilters = Depends(),
) -> PaginatedResponse[MovieListItemSchema]:
    movies, total = await service.list_movies(
        page=pagination.page,
        per_page=pagination.per_page,
        sort_by=sort_by,
        descending=descending,
        genre_id=filters.genre_id,
        star_id=filters.star_id,
        year_from=filters.year_from,
        year_to=filters.year_to,
        search=filters.q,
    )
    return PaginatedResponse[MovieListItemSchema].model_validate(
        {
            "items": movies,
            "total": total,
            "page": pagination.page,
            "per_page": pagination.per_page,
        },
        from_attributes=True,
    )


@router.get("/{movie_id}")
async def get_movie(
    movie_id: int,
    user: CurrentUserDep,
    service: MovieServiceDep,
) -> MovieDetailSchema:
    movie = await service.get_movie(movie_id=movie_id)
    return MovieDetailSchema.model_validate(movie)
