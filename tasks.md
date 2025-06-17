# Tasks

# Task 1: Adding the Paris Data Olypics data

## Vishal Singh: Data Analysis & Athlete Bio Integration

#### Focus: update `olympic_athlete_bio.csv`

#### Responsibilities
- Load `olympic_athlete_bio.csv` and `paris/athletes.csv`
- Check for Duplicates ( by name and DOB )
- Generate code for new athletes
- append to main file and save `olympic_athlete_bio.csv`

## Albin Parajuli: Event Results Integration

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
