from fastapi import APIRouter

from dependencies.auth import CurrentUserDep
from dependencies.common import PaginationDep
from dependencies.services import MovieServiceDep
from schemas.common import PaginatedResponse
from schemas.movies import MovieListItemSchema

router = APIRouter(prefix="/movies", tags=["movies"])


@router.get("")
async def get_all_movies(
    user: CurrentUserDep,
    service: MovieServiceDep,
    pagination: PaginationDep,
) -> PaginatedResponse[MovieListItemSchema]:
    movies, total = await service.list_movies(
        page=pagination.page,
        per_page=pagination.per_page,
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
