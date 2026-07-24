# Part 2: Case Study

## 1. Looking at your dataset, how accurate are these credit pages?

After ingesting around 1,000 productions from TMDb, I found the data to be generally reliable. Titles, release dates, genres, production companies, and major cast and crew members were mostly complete and consistent. 
Using TMDb's unique IDs also made it easy to avoid duplicate productions and people.

While ingesting the data, I noticed that some upcoming productions had missing runtime or production company information, and a few had incomplete credits. More generally, accuracy can vary because:

- Recently released or upcoming productions may have incomplete credits.
- Minor cast and crew members may be missing.
- Credits can change over time as productions update their official information.
- Some people may appear with different names or credits across sources.

For a product such as Mechanon's credit pages, TMDb would be a useful primary source, but I would not treat it as the only source of truth. Freshness tracking, and additional verification sources would improve reliability.

The current pipeline helps address some of these issues by storing people and productions separately and using TMDb IDs as stable identifiers rather than relying only on names.

---

## 2. If Mechanon needed this data refreshed daily from TMDb and eventually other sources, what would need to change?

The current pipeline is designed for an initial ingestion. A daily production system would require an incremental ingestion approach instead of repeatedly loading the entire dataset.

The main changes would be:

### Incremental updates

The system should track:

- when a record was last ingested
- when a record was last updated at the source
- ingestion status

Instead of requesting every production every day, the pipeline would only refresh records that have changed.

### Better ingestion tracking

A production pipeline would add tables such as:

- ingestion_runs
- ingestion_logs
- failed_records

This would make it possible to monitor pipeline health and retry only failed items.

### Multiple source handling

If additional sources were introduced, each source should be stored with metadata:

- source name
- source ID
- timestamp
- source priority

This allows the system to understand where each piece of information came from.

### Conflict resolution

When two sources disagree, the system would need rules such as:

- prefer official sources for specific fields
- prefer the most recently updated information
- maintain historical versions when necessary

The current relational model already supports this evolution because productions, people, and credits are separated entities rather than flattened records.

---

## 3. How would you combine this TMDb data with a second, messier source?

The first challenge would be identifying which productions and people refer to the same real-world entity across both datasets.

Possible matching strategies:

### Use stable identifiers where available

If both sources provide external IDs, those should be used as the strongest matching method.

Examples:

- TMDb ID
- IMDb ID
- internal provider IDs

### Use attribute matching when IDs are unavailable

For productions, matching could consider:

- title similarity
- release year
- production country
- runtime
- production companies

For people:

- name similarity
- date of birth
- known works
- existing external identifiers

### Use confidence scoring

Instead of automatically merging every match, the system could assign a confidence score.

Example:

High confidence:

- same external ID
- same title
- same release year

Medium confidence:

- similar title
- matching cast members

Low confidence:

- name-only match

Low-confidence cases should be reviewed manually rather than automatically merged.

### Maintain source lineage

The final system should keep track of:

- which source provided each field
- when it was updated
- confidence level

This prevents losing useful information when sources disagree.

Overall, I would treat TMDb as one trusted source rather than the single source of truth. A robust credit platform would combine multiple sources with clear matching rules and data lineage.