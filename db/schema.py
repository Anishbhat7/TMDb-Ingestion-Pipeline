from sqlalchemy import (
    Column,
    Integer,
    String,
    Float,
    Date,
    ForeignKey,
    UniqueConstraint,
    create_engine
)

from sqlalchemy.orm import declarative_base

Base = declarative_base()


# ------------------------
# Productions
# ------------------------
class Production(Base):
    __tablename__ = "productions"

    id = Column(Integer, primary_key=True)
    tmdb_id = Column(Integer, unique=True, nullable=False)

    title = Column(String, nullable=False)
    release_date = Column(Date)

    overview = Column(String)
    original_language = Column(String)

    popularity = Column(Float)
    vote_average = Column(Float)

    runtime = Column(Integer)


# ------------------------
# People
# ------------------------
class Person(Base):
    __tablename__ = "people"

    id = Column(Integer, primary_key=True)
    tmdb_person_id = Column(Integer, unique=True, nullable=False)

    name = Column(String, nullable=False)

    gender = Column(Integer)

    profile_path = Column(String)


# ------------------------
# Genres
# ------------------------
class Genre(Base):
    __tablename__ = "genres"

    id = Column(Integer, primary_key=True)
    tmdb_genre_id = Column(Integer, unique=True)

    name = Column(String, nullable=False)


# ------------------------
# Companies
# ------------------------
class Company(Base):
    __tablename__ = "companies"

    id = Column(Integer, primary_key=True)
    tmdb_company_id = Column(Integer, unique=True)

    name = Column(String, nullable=False)

    origin_country = Column(String)


# ------------------------
# Production <-> Genre
# ------------------------
class ProductionGenre(Base):
    __tablename__ = "production_genres"

    production_id = Column(
        Integer,
        ForeignKey("productions.id"),
        primary_key=True
    )

    genre_id = Column(
        Integer,
        ForeignKey("genres.id"),
        primary_key=True
    )


# ------------------------
# Production <-> Company
# ------------------------
class ProductionCompany(Base):
    __tablename__ = "production_companies"

    production_id = Column(
        Integer,
        ForeignKey("productions.id"),
        primary_key=True
    )

    company_id = Column(
        Integer,
        ForeignKey("companies.id"),
        primary_key=True
    )


# ------------------------
# Credits
# ------------------------
class Credit(Base):
    __tablename__ = "credits"

    id = Column(Integer, primary_key=True)

    production_id = Column(
        Integer,
        ForeignKey("productions.id"),
        nullable=False
    )

    person_id = Column(
        Integer,
        ForeignKey("people.id"),
        nullable=False
    )

    credit_type = Column(String)

    department = Column(String)

    job = Column(String)

    character = Column(String)

    billing_order = Column(Integer)

    __table_args__ = (
        UniqueConstraint(
            "production_id",
            "person_id",
            "credit_type",
            "job",
            "character",
            name="uq_credit"
        ),
    )