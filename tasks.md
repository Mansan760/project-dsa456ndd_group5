# Tasks

# Task 1: Adding the Paris Data Olypics data

## Albin Parajuli: Data Analysis & Athlete Bio Integration

#### Focus: update `olympic_athlete_bio.csv`

#### Responsibilities
- Load `olympic_athlete_bio.csv` and `paris/athletes.csv`
- Check for Duplicates ( by name and DOB )
- Generate code for new athletes
- append to main file and save `olympic_athlete_bio.csv`

## Vishal Singh: Event Results Integration

#### Focus: Merge data into `olympic_athlete_event_results.csv`

#### Responsibilities
- Load `paris/events.csv` and `olympic_athlete_event_results.csv`
- Check `paris/events.csv` and validate event/sports names to use in main file
- refer `paris/medallists.csv` to populate medal/pos fields
- `paris/teams.csv` look for `isTeamSport`
- Generate unique result ID
- Append unique records
- Save updated `olympic_athlete_event_results.csv`

## Mansan Silwal: Country File Update & Integrity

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

# Task 3: Adding Information

## Albin Parajuli: Age Calculation and Integration

**Focus: Add athlete ages to olympic_athlete_event_results.csv**

**Files Involved:**

•	`olympic_athlete_event_results.csv`
•	`olympic_athlete_bio.csv`
•	`olympic_games.csv`

**Responsibilities:**

•	Load olympic_athlete_event_results.csv, olympic_athlete_bio.csv, and olympic_games.csv.

•	For each event entry:

o	Find athlete’s birthdate from olympic_athlete_bio.
csv using athlete_id.

o	Get the start date of the Olympics edition from olympic_games.csv using edition_id.

o	Calculate age as of start date of the Olympics.

-	If birthdate is during the Olympics, still count as if birthday has occurred (i.e., subtract year only, no month/day comparison).

o	Add new age column to the result.

•	Append age to each record and save updated file as new_olympic_athlete_event_results.csv.

## Vishal Singh: Add 2024 & 2026 Olympics to Games File
**Focus: Add missing Olympic editions**

**File:** `olympic_games.csv`

**Responsibilities:**

•	Append the following entries:

edition_id,edition,city,country,start_date,end_date
2024,Games of the XXXIII Olympiad,Paris,France,26-Jul-2024,11-Aug-2024
2026,XXV Olympic Winter Games,Milano-Cortina,Italy,06-Feb-2026,22-Feb-2026

•	Ensure consistent format for start_date and end_date → dd-Mon-yyyy

•	Update and save the file as new_olympics_games.csv.

## Mansan Silwal: Generate Medal Summary File

**Focus: Create final summary of medals per country**

Output: new_medal_tally.csv

**Responsibilities:**

•	Load 'new_olympic_athlete_event_results.csv' and athlete bios (olympic_athlete_bio.csv)

•	For each edition and country (via NOC):

o	Count:

-Total number of unique athletes

-Total gold, silver, and bronze medals

o	Calculate total_medals = gold + silver + bronze

o	Get edition and edition_id from olympic_games.csv

o	Map each NOC to full Country name using 
olympics_country.csv

•	Write data with columns in this exact order:


edition,edition_id,Country,NOC,number_of_athletes,gold_medal_count,silver_medal_count,bronze_medal_count,total_medals

•	Save as new_medal_tally.csv

