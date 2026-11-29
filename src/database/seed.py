import asyncio
import random
from decimal import Decimal

from faker import Faker
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from database.models.accounts import User, UserGroup
from database.models.enums import UserGroupEnum
from database.models.movies import (
    Certification,
    Director,
    Genre,
    Movie,
    Star,
)
from database.session import async_session
from security.passwords import hash_password

fake = Faker()
Faker.seed(42)
random.seed(42)


async def get_or_create(session: AsyncSession, model, name: str):
    obj = (
        await session.execute(select(model).where(model.name == name))
    ).scalar_one_or_none()
    if obj is None:
        obj = model(name=name)
        session.add(obj)
        await session.flush()
    return obj


async def seed_reference(session: AsyncSession):
    genres = [
        await get_or_create(session, Genre, n)
        for n in ["Action", "Drama", "Comedy", "Sci-Fi", "Horror", "Thriller"]
    ]
    certs = [
        await get_or_create(session, Certification, n)
        for n in ["G", "PG", "PG-13", "R"]
    ]
    stars = [await get_or_create(session, Star, fake.name()) for _ in range(30)]
    directors = [await get_or_create(session, Director, fake.name()) for _ in range(10)]
    return genres, certs, stars, directors


async def seed_movies(session, genres, certs, stars, directors, count=50):
    for _ in range(count):
        name = fake.sentence(nb_words=3).rstrip(".")
        year = random.randint(1980, 2024)
        time = random.randint(80, 180)
        exists = (
            await session.execute(
                select(Movie.id).where(
                    Movie.name == name, Movie.year == year, Movie.time == time
                )
            )
        ).first()
        if exists:
            continue
        session.add(
            Movie(
                name=name,
                year=year,
                time=time,
                imdb=round(random.uniform(4, 9.5), 1),
                votes=random.randint(1_000, 2_000_000),
                meta_score=random.choice([None, round(random.uniform(30, 95), 1)]),
                gross=random.choice([None, round(random.uniform(1, 900), 1)]),
                description=fake.paragraph(),
                price=Decimal(random.randint(5, 30)),
                certification=random.choice(certs),
                genres=random.sample(genres, k=random.randint(1, 3)),
                stars=random.sample(stars, k=random.randint(2, 5)),
                directors=random.sample(directors, k=random.randint(1, 2)),
            )
        )


async def seed_users(session):
    groups = {g.name: g for g in (await session.execute(select(UserGroup))).scalars()}
    for email, group in [
        ("admin@example.com", UserGroupEnum.ADMIN),
        ("moderator@example.com", UserGroupEnum.MODERATOR),
        ("user@example.com", UserGroupEnum.USER),
    ]:
        if (
            await session.execute(select(User).where(User.email == email))
        ).scalar_one_or_none():
            continue
        user = User(email=email, group_id=groups[group].id, is_active=True)
        user._hashed_password = hash_password("qwerqwer")
        session.add(user)


async def main():
    async with async_session() as session:
        refs = await seed_reference(session)
        await seed_movies(session, *refs)
        await seed_users(session)
        await session.commit()
    print("Seed completed")


if __name__ == "__main__":
    asyncio.run(main())
