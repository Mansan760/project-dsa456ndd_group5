# Milestone 1 Problem Identification
## Member 2 – Albin Parajuli: Data Cleaning – Dates

### What unknown/wrong/inconsistent data is there?

- In `paris/athletes.csv`, the `born` column contains inconsistent date formats (e.g., year-only, full date in wrong order, or non-date strings).
- Some `born` values are missing entirely.
- In `olympic_games.csv`, some date rows are inconsistent — some include full dates, others only years or partial text.
- Some competition date ranges are written as "yyyy-yyyy" or inconsistent separators.

---

### How will wrong/unknown data be handled?

- Any invalid or unreadable dates will be replaced with an empty string (`""`).
- Year-only values will also be treated as empty to avoid inaccurate guesses.
- All valid date values will be reformatted to `dd-Mon-yyyy`.

---

### How is the Paris data organized and how do you extract this information so that it is consistent with the original data?

- The `paris/athletes.csv` is structured similarly to the original but uses different formats for the `born` column.
- We’ll parse all values, attempt date conversion using `datetime.strptime()`, and standardize format to `dd-Mon-yyyy`.
- For `olympic_games.csv`, if the date is a range, it will be parsed into the format `dd-Mon-yyyy to dd-Mon-yyyy`.

---

### How will you be able to tell if your application is working?

- By manually verifying that:
  - All `born` values in `new_olympic_athlete_bio.csv` follow the format `dd-Mon-yyyy`
  - All date ranges in `new_olympics_games.csv` use the correct pattern `dd-Mon-yyyy to dd-Mon-yyyy`
- No broken values, no extra columns, and cleaned outputs open correctly in Excel or text editor
