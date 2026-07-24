# TMDb Ingestion Pipeline

A Python-based data ingestion pipeline that extracts movie metadata and credits from The Movie Database (TMDb) API, models the data relationally, and stores it in a local SQLite database.

---

# Project Overview

The goal of this project is to build a reliable ingestion pipeline that:

- Pulls production data from a real external API
- Handles pagination and API failures
- Models productions, people, and credits as relational data
- Parses and normalizes incoming API data into a relational structure
- Prevents duplicate records during re-runs
- Provides queryable output from the stored dataset

The pipeline ingests approximately 1,000 popular movies from TMDb along with their cast and crew information.

---

# Architecture

    TMDb API
        |
    TMDBClient
        |
    Ingestion Pipeline
        |
    Data validation + normalization
        |
    SQLite Database
        |
    SQL Queries


---

# Project Structure

```text
TMDb-Ingestion-Pipeline/
│
├── api/
│   └── tmdb_client.py
│
├── db/
│   ├── database.py
│   └── schema.py
│
├── pipeline/
│   └── ingest.py
│
├── queries.py
├── config.py
├── main.py
├── requirements.txt
└── README.md
```


---

# Technologies Used

- Python 3
- SQLite
- SQLAlchemy ORM
- Requests library
- TMDb API

---

# Setup Instructions

Python version - 3.14.0

```bash
1. Clone repository
git clone https://github.com/Anishbhat7/TMDb-Ingestion-Pipeline.git

cd TMDb-Ingestion-Pipeline

2. Create virtual environment
python -m venv .venv

Activate:

macOS/Linux
source .venv/bin/activate
Windows
.venv\Scripts\activate

3. Install dependencies
pip install -r requirements.txt

4. Configure TMDb API key

Create a file:
.env

Add:
TMDB_API_KEY=<your_api_key>

The API key can be obtained by creating an account at TMDb.

Running the Pipeline

Run:
python main.py
```

## Flow

The pipeline will:

Create the SQLite database
Fetch popular movies from TMDb
Retrieve movie metadata
Retrieve credits
Store productions, people, companies, genres, and relationships
Data Selection Strategy

The dataset was selected using popular movies endpoint of TMDb:

    /movie/popular

with pagination.

This approach was chosen because:

    It represents content likely to be viewed by users
    It provides a diverse collection of productions
    It avoids manually selecting records
    It resembles a real content catalogue ingestion workflow

Approximately 1,000 productions are collected by processing around 50 pages.

## Database Schema:

The database is normalized into multiple tables.

### productions

Stores movie-level metadata.

Columns:

    TMDb production ID
    title
    release date
    overview
    language
    popularity
    rating
    runtime

### person

Stores unique people involved in productions.

Examples:

actors
directors
writers
producers

TMDb person IDs are used as identifiers.

### credits

Stores the relationship between productions and people.

Contains:

    production
    person
    credit type
    department
    job
    character
    billing order

This represents the many-to-many relationship:

Production <----> Person

### genres

Stores reusable genre entities.

### companies

Stores production companies.

## Relationship Tables

### production_genres

Connects productions and genres.

### production_companies

Connects productions and companies.

## Why this schema?

The schema was designed as a normalized relational model because productions, people, companies, and genres have many-to-many relationships.

For example, one production can have many people involved, and one person can work on many productions. Instead of storing credits as a flattened table, separate entity tables (`productions`, `people`, `companies`, `genres`) are connected through relationship tables (`credits`, `production_companies`, `production_genres`).

This avoids duplicate data, makes updates easier, and allows queries such as:
- finding all productions a person worked on
- finding all people involved in a production
- filtering productions by genre or production company

TMDb IDs are stored as external identifiers because names are not reliable keys and can vary across sources.

## Handling Data Quality Issues

### Missing fields

TMDb responses may contain missing values.

The pipeline uses safe access patterns: movie.get("overview") instead of direct indexing.

Missing values are stored as NULL.

### Duplicate handling

TMDb IDs are used as canonical identifiers. Examples: Production: tmdb_id  Person: tmdb_person_id Company: tmdb_company_id 

This avoids relying on names, which may vary.

### Person name differences

The same person may appear with slightly different names across sources. Instead of matching by name, the pipeline uses TMDb's unique person ID.

This avoids duplicate people records.

### API Reliability Handling

The API client handles:

    Pagination
    
    The ingestion process iterates through multiple TMDb pages.
    
    HTTP 429 responses are handled using exponential backoff.
    
    Network failures are retried automatically.
    
    Failed records do not stop the complete ingestion process.
    
    Idempotency: The pipeline is safe to run multiple times.

Before inserting:

    Productions are checked by TMDb ID
    People are checked by TMDb person ID
    Companies are checked by TMDb company ID
    Genres are checked by TMDb genre ID
    Credits are checked before insertion

Running the pipeline again will not create duplicate records.
It does not update changed records.

## Query Examples

The project includes:

    queries.py

which demonstrates querying structured data.

Run:

    python queries.py

## First Issue

The first issues encountered were API connection failures caused by repeated requests.

Examples:

ConnectionResetError

The pipeline was updated to:

    retry failed requests
    continue processing remaining movies
    avoid losing already processed records

Another issue was schema changes during development. Since SQLite does not automatically update tables when models change, the database had to be recreated during development.

For production usage, migrations would be introduced.

## Possible Improvements

If this were moved closer to production, I would improve:

    Incremental ingestion

Instead of loading everything repeatedly:

    track last successful ingestion time and ingest only changed records
    Better observability

I would add:

    structured logging
    ingestion metrics
    failed record tracking
    Data versioning

I would also store:

    source timestamp
    ingestion timestamp
    source system

to understand changes over time.

For scheduled refreshes, the ingestion would be extended using an upsert approach where existing records are updated when TMDb changes metadata instead of only skipping existing records.

## Output

The final database provides structured credit and production data that could support applications such as searchable credit pages, production metadata pages, and automated content catalogue updates.