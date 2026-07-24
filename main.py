from api.tmdb_client import TMDBClient
from db.database import create_database
from pipeline.ingest import IngestionPipeline


def main():
    create_database()
    print("Database created successfully.")

    pipeline = IngestionPipeline()

    pipeline.ingest_movies(pages=50)


if __name__ == "__main__":
    main()