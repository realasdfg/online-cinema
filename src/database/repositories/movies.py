from database.models.movies import Certification, Director, Genre, Movie, Star
from database.repositories.repository import SQLAlchemyRepository


class MovieRepository(SQLAlchemyRepository[Movie]):
    model = Movie


class StarRepository(SQLAlchemyRepository[Star]):
    model = Star


class GenreRepository(SQLAlchemyRepository[Genre]):
    model = Genre


class DirectorRepository(SQLAlchemyRepository[Director]):
    model = Director


class CertificationRepository(SQLAlchemyRepository[Certification]):
    model = Certification
