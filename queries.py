from sqlalchemy import func

from db.database import SessionLocal

from db.schema import (
    Production,
    Person,
    Credit
)


def top_rated_movies(limit=10):

    session = SessionLocal()

    movies = (
        session.query(
            Production.title,
            Production.vote_average
        )
        .order_by(
            Production.vote_average.desc()
        )
        .limit(limit)
        .all()
    )

    print("\nTop Rated Movies")
    print("----------------")

    for movie in movies:
        print(
            f"{movie.title}: {movie.vote_average}"
        )

    session.close()


def most_credited_people(limit=10):

    session = SessionLocal()

    people = (
        session.query(
            Person.name,
            func.count(Credit.id)
            .label("credit_count")
        )
        .join(
            Credit,
            Person.id == Credit.person_id
        )
        .group_by(
            Person.id
        )
        .order_by(
            func.count(Credit.id).desc()
        )
        .limit(limit)
        .all()
    )

    print("\nPeople With Most Credits")
    print("------------------------")

    for person in people:
        print(
            f"{person.name}: {person.credit_count}"
        )

    session.close()


if __name__ == "__main__":

    top_rated_movies()
    most_credited_people()