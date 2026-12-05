from typing import Generic

from sqlalchemy.ext.asyncio import AsyncSession

from database.repositories.repository import SQLAlchemyRepository, TModel


class BaseService(Generic[TModel]):
    def __init__(
        self, session: AsyncSession, repo_class: type[SQLAlchemyRepository[TModel]]
    ):
        self._session = session
        self._repo: SQLAlchemyRepository[TModel] = repo_class(session)
