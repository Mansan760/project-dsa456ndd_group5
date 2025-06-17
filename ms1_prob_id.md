# Milestone 1 Problem Identification

## what unknown wrong data is there?

- Some fields are inconsistent and not complete. ( Eg. missing BirthDates and missing height/weight)
- There's some variation in static names, some include spelling mistakes, therefore, detecting duplicates can be harder
- events could have different formatting than what is main dataset (`event` field)
- Some countries or NOCs could be present in paris data but missing in `olympics_country.csv` 

## how will wrong/unknown data be handled?

- Some missing fields will be left blank or marked NULL if not important
- Incorrect formatted will be corrected where possible
- For missing countries or NOCs, we could refer to `paris/nocs.csv` and then append them to `olympics_country.csv`
- Unnecessary whitespace or case will be normalized to maintain consistency in data
- Use of scripts to highlight missing rows

## how will Paris data organized? How does this relate to the original data file?

- Paris athletes will be compared against existing records in `olympic_athlete_bio.csv`.
    - If new, then assigned new athlete_id and appended.
- Paris events will be formatted to match `olympic_athlete_event_results.csv` and added only if not already present.
- Validation for consistency

### how will you determine the duplicate athlete entries?

-  Primarly, check for `name` and `birth_date` from `paris/atheletes.csv` and compare with `olympic_athlete_bio.csv`
- Normalization to reduce inconsistency and mismatch( upper case and lower cases)
- if a match was found, reuse the existing id.

## How will you be able to tell if your application was working?

- by checking if all ID is consistent across files
- check for `athlete_id` from  `olympic_athlete_event_results.csv` being present in `olympic_athlete_bio.csv`
- All events and sports are present in events.csv, all NOCs in `olympics_country.csv`
- Scripts to check for duplicates
- Compare for before and after resuls correctly

## Are there specfic records that you can check?

- Yes
