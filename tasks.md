# Tasks

# Task 1: Adding the Paris Data Olypics data

## Member 1: Data Analysis & Athlete Bio Integration

#### Focus: update `olympic_athlete_bio.csv`

#### Responsibilities
- Load `olympic_athlete_bio.csv` and `paris/athletes.csv`
- Check for Duplicates ( by name and DOB )
- Generate code for new athletes
- append to main file and save `olympic_athlete_bio.csv`

## Member 2: Event Results Integration

#### Focus: Merge data into `olympic_athlete_event_results.csv`

#### Responsibilities
- Load `paris/events.csv` and `olympic_athlete_event_results.csv`
- Check `paris/events.csv` and validate event/sports names to use in main file
- refer `paris/medallists.csv` to populate medal/pos fields
- `paris/teams.csv` look for `isTeamSport`
- Generate unique result ID
- Append unique records
- Save updated `olympic_athlete_event_results.csv`

## Member 3: Country File Update & Integrity

#### Focus: Update `olympics_country.csv` and verify overall dataset integrity

#### Responsibilities:
- Load existing and Paris country data.
- Add only new countries, and sort the file alphabetically.
- refer to `paris/nocs.csv` for code and country
- Perform final QA checks:
    - Ensure all IDs are unique across files.
    - No duplicate athlete entries.
    - Event results are correctly matched to athlete IDs.
    - Data formats are consistent.

# Task 2: Cleaning the Data

## Vishal Singh: Cleaning `born` column in athletes file

**File:** `paris/athletes.csv`  
**Column:** `born`

**Responsibilities:**
- Detect and parse various date formats in the `born` column.
- Convert all valid dates to the format: `dd-Mon-yyyy` (e.g., `25-Feb-2025`).
- Replace any:
  - Missing dates → with empty string.
  - Incomplete dates (e.g., year-only or month-year) → leave empty or estimate reasonably.
- Output cleaned data to `new_olympic_athlete_bio.csv`.

---

## Albin Parajuli: Cleaning inconsistent single dates

**File:** `olympic_games.csv`  
**Column(s):** single-date fields

**Responsibilities:**
- Identify and convert all single-date fields to the format `dd-Mon-yyyy`.
- Fix partial or year-only entries by either:
  - Estimating (if reasonable), or
  - Leaving the field empty.
- Ensure every single date field matches the expected format.
- Output cleaned data to `new_olympics_games.csv`.

---

## Mansan Silwal: Formatting competition date ranges

**File:** `olympic_games.csv`  
**Field:** date ranges like "yyyy-yyyy", "Feb–May", etc.

**Responsibilities:**
- Clean date ranges by converting them into: `dd-Mon-yyyy to dd-Mon-yyyy`
- Handle inconsistent separators (e.g., `-`, `–`, `to`)
- If either end of range is missing or invalid, set the whole field as empty.
- Ensure consistent formatting in final `new_olympics_games.csv`.
