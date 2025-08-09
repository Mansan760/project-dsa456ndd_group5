# Milestone 2 Analysis



-Team & Scope

Repo inputs: olympic_athlete_bio.csv, olympic_athlete_event_results.csv, olympics_country.csv, olympics_games.csv, and Paris files under paris/ (athletes.csv, events.csv, medallists.csv, teams.csv, nocs.csv).

-Team roles (from tasks.md):

##Albin Parajuli — Athlete bio integration; cleaning single-date fields in olympics_games.csv; add age to event results.

##Vishal Singh — Event results integration (Paris); games additions (2024, 2026).

##Mansan Silwal — Country/NOC updates; medal tally generation.



This analysis explains our assumptions/decisions, data structures, processing flow, and runtime using the variables required by the spec.


---

# 1) Assumptions & Decisions

## -Data normalization

Dates: Target format is dd-Mon-yyyy (e.g., 26-Jul-2024).

Birth dates (born in paris/athletes.csv) → normalize to dd-Mon-yyyy, else empty string if invalid or missing.

Games dates (start_date, end_date in olympics_games.csv) → normalize to dd-Mon-yyyy.

Date ranges (if any appear) → dd-Mon-yyyy to dd-Mon-yyyy. If either side invalid → write empty string.


Names: Trim, collapse internal whitespace to single space, and case-normalize (consistent title/lower as chosen in code). No fuzzy matching.

Sports/Events: Trim/case-normalize. If minor variants exist (e.g., extra spaces), map to a canonical label via a small dictionary. Unknown labels are passed through.

## -De-duplication & IDs

Duplicate athletes: Two athletes are considered the same if (normalized full name, normalized DOB) match.

If a match exists in olympic_athlete_bio.csv, reuse the existing athlete_id.

Otherwise, create a new athlete_id (monotonic counter or prefix+counter).


Event result identity: For Paris rows we create a stable result_id based on a composite of fields (e.g., edition_id|athlete_id|sport|event|round|position). We use either the composite string directly or its hash, and we guard against duplicates with a set.

Team sports: If an event is a team sport (from paris/teams.csv / isTeamSport), medal assignment is expanded to all team members listed for that team+edition.


## -NOCs/Countries

Prefer olympics_country.csv for NOC→Country. If a new NOC appears in Paris data, look up in paris/nocs.csv; if still unknown, keep NOC and leave Country blank. new_olympics_country.csv includes any newly discovered NOCs, sorted.


## - Age field (new column in results)

Age at games start = (games start year − birth year) with month/day check; if DOB or start date missing/unparsable → leave age empty. (Matches Task 3: Albin.)



---

# 2) Data Structures (Python built-ins only)

We use csv, dict, set, list, tuple.

## -Indices for O(1) joins/lookups

athlete_by_key[(name_clean, dob_clean)] → athlete_row/athlete_id

athlete_by_id[athlete_id] → athlete_row

games_by_edition_id[edition_id] → (start_date, end_date, edition, city, country)

noc_to_country[NOC] → Country

team_members[(edition_id, team_id)] → set(athlete_id)

Optional: canonical_event[(sport_norm, event_norm)] → (sport_canon, event_canon)


## -Duplicate guards

seen_athlete_keys (same as athlete_by_key.keys())

seen_result_ids for Paris event rows


## -Lists hold file rows to preserve order on write.


Why: Dicts+sets give average O(1) membership and join operations, which is essential when merging Paris data into large originals. Lists make CSV read/write straightforward. Memory cost is linear in the number of indexed rows, acceptable for these inputs.


---

# 3) Processing Flow (what the program does)

## Load inputs
Read original files and Paris files using csv.reader.


## Build indices

athlete_by_key and athlete_by_id from olympic_athlete_bio.csv (name+DOB key).

games_by_edition_id from olympics_games.csv (after date normalization).

noc_to_country from olympics_country.csv (augmented with paris/nocs.csv where needed).

team_members from paris/teams.csv (edition+team → set of athlete_ids).



## Clean/normalize

Normalize dates to dd-Mon-yyyy or empty.

Normalize names, NOCs, sports/events.

Ensure olympics_games.csv includes 2024 (Paris) and 2026 (Milano-Cortina) in normalized date format (Task: Vishal).



## Integrate Paris athletes (paris/athletes.csv)

For each row, compute (name_clean, dob_clean); if new, assign new athlete_id, append to bios, update indices; if existing, reuse athlete_id.



## Integrate Paris events (paris/events.csv + paris/medallists.csv)

Ensure referenced athlete_id exists (create via step 4 if missing).

Canonicalize sport/event names.

Compute a stable result_id; skip if already seen.

If the event is a team medal, expand medal to all team members from team_members.

Append to new_olympic_athlete_event_results.csv.



## Compute age (Task 3: Albin)

For each result row, join athlete_id → DOB and edition_id → start_date, compute age (or blank), and write into the age column at end.



## Update NOCs/Countries

Add any new NOCs discovered to new_olympics_country.csv (sorted); keep original rows otherwise.



## Medal Tally (Task: Mansan)

Group results by (edition_id, NOC).

Track distinct athlete_ids, and counts of gold/silver/bronze (per result rows).

Join edition_id → edition and NOC → Country.

Produce new_medal_tally.csv with header:

edition, edition_id, Country, NOC, number_of_athletes, 
gold_medal_count, silver_medal_count, bronze_medal_count, total_medals



## Write outputs

new_olympic_athlete_bio.csv

new_olympic_athlete_event_results.csv (with age column)

new_olympics_country.csv

new_olympics_games.csv (dates normalized + added editions)

new_medal_tally.csv





---

## Runtime Analysis (as requested)

Let:

n = #rows in olympic_athlete_event_results.csv (original)

a = #rows in olympic_athlete_bio.csv

p = #rows in paris/athletes.csv

e = #rows in paris/events.csv

m = #rows in paris/medallists.csv


(Other files like games/country are small constants by comparison.)

4.1 Clean all data

Build indices: O(a) for athletes, plus O(1) per small games/country rows.

Normalize while streaming each file once.
Time: Θ(a + n + p + e + m)


4.2 Add Paris data

Bios merge: membership test in dict for each of p rows → O(p).

Events merge: per Paris event row do constant joins and duplicate check → O(e).

Medals expansion/join: lookup per medal row → O(m).
Time: Θ(p + e + m) (indices built once)


4.3 Generate medal results (all games)

Single pass over combined result rows (≈ n + e) updating dict-based aggregates and per-group sets of athletes.
Time: Θ(n + e)


4.4 Space

Indices and sets are linear in input size: O(a + p + e + m); lists hold rows for output.



---
## Why these choices meet the rubric

Data structure description: We state each dict/set, its key, and what it gives us (O(1) joins, duplicate checks).

Assumptions & decisions: Clear rules for duplicates, dates, NOCs, team medals, IDs, and age calculation.

Processing description: End-to-end pipeline that matches our tasks and file outputs.

Analysis: Runtimes expressed in n, a, p, e, m with linear passes and dominant terms identified.



---

## Validation & Timing

Validation checks:

Every athlete_id in results exists in bios.

age blank only when DOB or games start is missing/unparsable.

new_medal_tally.csv: total_medals = gold + silver + bronze.

Games include 2024 and 2026 with normalized dates.


Timing (CI runner): Implementations are linear-time passes with dict/set lookups; expected to pass the < 15s target comfortably for Level 3, with Level 4 feasible if I/O is efficient.



---

# -Notes tied to our repo

project.py currently writes all required new_* files and adds the age header with empty values; MS2 implementation completes: date normalization, Paris merges, age computation, team medal expansion, and medal tally logic exactly as described here.

tasks.md roles are reflected in the responsibilities above.
