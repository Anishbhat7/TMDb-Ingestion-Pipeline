from datetime import datetime

from api.tmdb_client import TMDBClient
from db.database import SessionLocal

from db.schema import (
    Production,
    Genre,
    Company,
    ProductionGenre,
    ProductionCompany,
    Person,
    Credit
)


class IngestionPipeline:

    def __init__(self):
        self.client = TMDBClient()
        self.session = SessionLocal()


    def parse_date(self, date_string):
        if not date_string:
            return None

        try:
            return datetime.strptime(
                date_string,
                "%Y-%m-%d"
            ).date()

        except ValueError:
            return None


    def ingest_movies(self, pages=1):

        for page in range(1, pages + 1):
            print(f"Processing page {page}")
            response = self.client.get_popular_movies(page)

            if response is None:
                continue

            movies = response.get(
                "results",
                []
            )

            for movie in movies:
                try:
                    self.process_movie(
                        movie["id"]
                    )

                except Exception as e:

                    print(
                        f"Failed movie {movie['id']}: {e}"
                    )

                    self.session.rollback()

        self.session.close()


    def process_movie(self, movie_id):

        details = self.client.get_movie_details(
            movie_id
        )

        if details is None:
            return

        production = self.insert_production(
            details
        )

        self.insert_genres(
            production.id,
            details.get("genres", [])
        )

        self.insert_companies(
            production.id,
            details.get(
                "production_companies",
                []
            )
        )

        self.insert_credits(
            production.id,
            movie_id
        )

        self.session.commit()

        print(
            f"Inserted: {production.title}"
        )


    def insert_production(self, movie):

        existing = (
            self.session.query(Production)
            .filter_by(
                tmdb_id=movie["id"]
            )
            .first()
        )

        if existing:
            return existing

        production = Production(
            tmdb_id=movie["id"],
            title=movie.get(
                "title"
            ),
            release_date=self.parse_date(
                movie.get(
                    "release_date"
                )
            ),
            overview=movie.get(
                "overview"
            ),
            original_language=movie.get(
                "original_language"
            ),
            popularity=movie.get(
                "popularity"
            ),
            vote_average=movie.get(
                "vote_average"
            ),
            runtime=movie.get(
                "runtime"
            )
        )

        self.session.add(
            production
        )
        self.session.flush()

        return production


    def insert_genres(
        self,
        production_id,
        genres
    ):

        for genre in genres:

            genre_obj = (
                self.session.query(Genre)
                .filter_by(
                    tmdb_genre_id=genre["id"]
                )
                .first()
            )

            if not genre_obj:

                genre_obj = Genre(
                    tmdb_genre_id=genre["id"],
                    name=genre["name"]
                )

                self.session.add(
                    genre_obj
                )

                self.session.flush()

            exists = (
                self.session.query(
                    ProductionGenre
                )
                .filter_by(
                    production_id=production_id,
                    genre_id=genre_obj.id
                )
                .first()
            )

            if not exists:

                self.session.add(
                    ProductionGenre(
                        production_id=production_id,
                        genre_id=genre_obj.id
                    )
                )


    def insert_companies(
        self,
        production_id,
        companies
    ):

        for company in companies:

            company_obj = (
                self.session.query(Company)
                .filter_by(
                    tmdb_company_id=company["id"]
                )
                .first()
            )

            if not company_obj:
                company_obj = Company(
                    tmdb_company_id=company["id"],
                    name=company.get(
                        "name"
                    ),
                    origin_country=company.get(
                        "origin_country"
                    )
                )

                self.session.add(
                    company_obj
                )

                self.session.flush()

            exists = (
                self.session.query(
                    ProductionCompany
                )
                .filter_by(
                    production_id=production_id,
                    company_id=company_obj.id
                )
                .first()
            )

            if not exists:

                self.session.add(
                    ProductionCompany(
                        production_id=production_id,
                        company_id=company_obj.id
                    )
                )


    def insert_credits(
        self,
        production_id,
        movie_id
    ):

        credits = self.client.get_movie_credits(
            movie_id
        )

        if credits is None:
            return

        # CAST
        for actor in credits.get(
            "cast",
            []
        ):

            person = self.insert_person(
                actor
            )

            exists = (
                self.session.query(Credit)
                .filter_by(
                    production_id=production_id,
                    person_id=person.id,
                    credit_type="CAST",
                    character=actor.get(
                        "character"
                    )
                )
                .first()
            )

            if not exists:

                self.session.add(
                    Credit(
                        production_id=production_id,
                        person_id=person.id,
                        credit_type="CAST",
                        department=None,
                        job=None,
                        character=actor.get(
                            "character"
                        ),
                        billing_order=actor.get(
                            "order"
                        )
                    )
                )

        # CREW
        for member in credits.get(
            "crew",
            []
        ):
            person = self.insert_person(
                member
            )

            exists = (
                self.session.query(Credit)
                .filter_by(
                    production_id=production_id,
                    person_id=person.id,
                    credit_type="CREW",
                    job=member.get(
                        "job"
                    )
                )
                .first()
            )

            if not exists:

                self.session.add(
                    Credit(
                        production_id=production_id,
                        person_id=person.id,
                        credit_type="CREW",
                        department=member.get(
                            "department"
                        ),
                        job=member.get(
                            "job"
                        ),
                        character=None,
                        billing_order=None
                    )
                )


    def insert_person(
        self,
        data
    ):

        existing = (
            self.session.query(Person)
            .filter_by(
                tmdb_person_id=data["id"]
            )
            .first()
        )

        if existing:
            return existing

        person = Person(
            tmdb_person_id=data["id"],
            name=data.get(
                "name"
            ),
            gender=data.get(
                "gender"
            ),
            profile_path=data.get(
                "profile_path"
            )
        )

        self.session.add(
            person
        )

        self.session.flush()

        return person