## Task 2: Cleaning the Data

---

### Vishal Singh: Cleaning `born` column in athletes file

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

### Albin Parajuli: Cleaning dates in `olympic_games.csv`

**File:** `olympic_games.csv`  
**Column(s):** Date fields with inconsistent format

**Responsibilities:**
- Identify and convert all date fields to the format `dd-Mon-yyyy`.
- Fix partial or year-only entries by either:
  - Estimating (if reasonable), or
  - Leaving the field empty.
- Ensure every date field matches the expected output format.
- Save result as `new_olympics_games.csv`.

---

### Mansan Silwal: Formatting competition date ranges

**File:** `olympic_games.csv`  
**Field:** Date ranges like "yyyy-yyyy", "Feb–May", etc.

**Responsibilities:**
- Clean date ranges by converting them into: `dd-Mon-yyyy to dd-Mon-yyyy`
- Handle inconsistent separators (e.g., `-`, `–`, `to`)
- If either end of range is missing or invalid, set the whole field as empty.
- Ensure consistent formatting in final `new_olympics_games.csv`.
