## Task 2: Cleaning the Data

---

<<<<<<< HEAD
### Vishal Singh: Cleaning `born` column in athletes file
=======
## Vishal Singh: Data Analysis & Athlete Bio Integration
>>>>>>> 3c82b03634b8752a2dd304cb8fc679c8cb04c6ce

**File:** `paris/athletes.csv`  
**Column:** `born`

**Responsibilities:**
- Detect and parse various date formats in the `born` column.
- Convert all valid dates to the format: `dd-Mon-yyyy` (e.g., `25-Feb-2025`).
- Replace any:
  - Missing dates → with empty string.
  - Incomplete dates (e.g., year-only or month-year) → leave empty or estimate reasonably.
- Output cleaned data to `new_olympic_athlete_bio.csv`.

<<<<<<< HEAD
---
=======
## Albin Parajuli: Event Results Integration
>>>>>>> 3c82b03634b8752a2dd304cb8fc679c8cb04c6ce

### Albin Parajuli: Cleaning dates in `olympic_games.csv`

**File:** `olympic_games.csv`  
**Column(s):** date fields with inconsistent format

<<<<<<< HEAD
**Responsibilities:**
- Identify and convert all date fields to the format `dd-Mon-yyyy`.
- Fix partial or year-only entries by either:
  - Estimating (if reasonable), or
  - Leaving the field empty.
- Ensure every date field matches the expected output format.
- Save result as `new_olympics_games.csv`.
=======
## Mansan Silwal: Country File Update & Integrity
>>>>>>> 3c82b03634b8752a2dd304cb8fc679c8cb04c6ce

---

### Mansan Silwal: Formatting competition date ranges

**File:** `olympic_games.csv`  
**Field:** date ranges like "yyyy-yyyy", "Feb–May", etc.

**Responsibilities:**
- Clean date ranges by converting them into: `dd-Mon-yyyy to dd-Mon-yyyy`
- Handle inconsistent separators (e.g., `-`, `–`, `to`)
- If either end of range is missing or invalid, set the whole field as empty.
- Ensure consistent formatting in final `new_olympics_games.csv`.
