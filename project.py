# Feel free to add additional python files to this project and import
# them in this file. However, do not change the name of this file
# Avoid the names ms1check.py and ms2check.py as those file names
# are reserved for the autograder

# To run your project use:
#     python runproject.py

# This will ensure that your project runs the way it will run in the
# the test environment



import csv
from datetime import datetime

# ---------- CSV helpers ----------

def read_csv_file(file_name):
    """Return rows (list[list[str]]). First row is header."""
    data_set = []
    with open(file_name, mode='r', encoding="utf-8-sig") as f:
        for row in csv.reader(f):
            data_set.append(row)
    return data_set

def write_csv_file(file_name, data_set):
    """Write rows (list[list[str]]) to file_name."""
    with open(file_name, mode='w', newline='', encoding="utf-8-sig") as f:
        w = csv.writer(f)
        w.writerows(data_set)

def header_index_map(header):
    """Map column name (case-insensitive) -> index."""
    return {name.strip().lower(): i for i, name in enumerate(header)}

def find_idx(hmap, *candidates):
    """Return index of the first candidate name present in header map, else -1."""
    for c in candidates:
        if c.lower() in hmap:
            return hmap[c.lower()]
    return -1

# ---------- Date helpers ----------

_FMT_OUT = "%d-%b-%Y"  # dd-Mon-yyyy

_CANDIDATE_INPUT_FORMATS = [
    "%d-%b-%Y", "%Y-%m-%d", "%d/%m/%Y", "%m/%d/%Y",
    "%d %b %Y", "%b %d, %Y", "%d-%m-%Y", "%Y/%m/%d",
    "%Y.%m.%d", "%d.%m.%Y", "%Y-%m", "%Y/%m"
]

def to_ddMonYYYY(s):
    """Parse many formats -> 'dd-Mon-yyyy'. Return '' if invalid/missing/too short."""
    if not s:
        return ""
    s = s.strip()
    if not s or s.lower() in {"na", "null", "none"}:
        return ""
    # Year-only or garbage -> blank
    if s.isdigit() and len(s) == 4:
        return ""
    for fmt in _CANDIDATE_INPUT_FORMATS:
        try:
            dt = datetime.strptime(s, fmt)
            return dt.strftime(_FMT_OUT)
        except Exception:
            pass
    # last attempt: try to split on common separators and rebuild
    for sep in ["–", "—", "-", "to"]:
        if sep in s and len(s.split(sep)) == 2:
            # a range, caller should handle ranges elsewhere
            return ""
    return ""

def year_from_ddMonYYYY(s):
    """Return int year from dd-Mon-yyyy, or None."""
    try:
        return datetime.strptime(s, _FMT_OUT).year
    except Exception:
        return None

# ---------- Pipeline steps ----------

def clean_and_augment_games(games_rows):
    """
    Normalize start/end dates, ensure 2024 & 2026 exist.
    Returns new list of rows.
    Expected cols: edition_id, edition, city, country, start_date, end_date
    """
    if not games_rows:
        return games_rows
    header = games_rows[0][:]
    hmap = header_index_map(header)

    # Ensure required columns exist (best-effort)
    for needed in ["edition_id","edition","city","country","start_date","end_date"]:
        if needed not in hmap:
            header.append(needed)
            hmap = header_index_map(header)
    out = [header]

    # Normalize existing rows
    seen_editions = set()
    for r in games_rows[1:]:
        row = r[:] + [""] * max(0, len(header) - len(r))
        start_i = find_idx(hmap, "start_date")
        end_i   = find_idx(hmap, "end_date")
        edid_i  = find_idx(hmap, "edition_id")
        # Clean dates
        if start_i != -1:
            row[start_i] = to_ddMonYYYY(row[start_i])
        if end_i != -1:
            row[end_i] = to_ddMonYYYY(row[end_i])
        if edid_i != -1:
            seen_editions.add(row[edid_i])
        out.append(row)

    # Add 2024 & 2026 if missing (spec requirement)
    additions = [
        ["2024", "Games of the XXXIII Olympiad", "Paris", "France",
         "26-Jul-2024", "11-Aug-2024"],
        ["2026", "XXV Olympic Winter Games", "Milano-Cortina", "Italy",
         "06-Feb-2026", "22-Feb-2026"],
    ]
    edid_i = find_idx(hmap, "edition_id")
    for a in additions:
        edid = a[0]
        if edid_i == -1 or edid not in seen_editions:
            row = [""] * len(header)
            row[find_idx(hmap, "edition_id")] = a[0]
            row[find_idx(hmap, "edition")]    = a[1]
            row[find_idx(hmap, "city")]       = a[2]
            row[find_idx(hmap, "country")]    = a[3]
            row[find_idx(hmap, "start_date")] = a[4]
            row[find_idx(hmap, "end_date")]   = a[5]
            out.append(row)

    return out

def add_age_column(results_rows, bio_rows, games_rows):
    """
    Add 'age' column to results; age = start_year - birth_year (per MS1 Task 3 rule).
    If DOB or start_date missing -> age is ''.
    """
    if not results_rows:
        return results_rows

    # Build lookups
    bio_h  = header_index_map(bio_rows[0])
    res_h  = header_index_map(results_rows[0])
    game_h = header_index_map(games_rows[0])

    aid_b  = find_idx(bio_h, "athlete_id")
    born_b = find_idx(bio_h, "born","birth_date","dob")

    aid_r  = find_idx(res_h, "athlete_id")
    edid_r = find_idx(res_h, "edition_id")

    edid_g = find_idx(game_h, "edition_id")
    start_g= find_idx(game_h, "start_date")

    # athlete_id -> birth year
    birth_year = {}
    for r in bio_rows[1:]:
        if aid_b == -1 or born_b == -1: continue
        y = year_from_ddMonYYYY(to_ddMonYYYY(r[born_b]))
        if y is not None:
            birth_year[r[aid_b]] = y

    # edition_id -> start year
    start_year = {}
    for r in games_rows[1:]:
        if edid_g == -1 or start_g == -1: continue
        y = year_from_ddMonYYYY(to_ddMonYYYY(r[start_g]))
        if y is not None:
            start_year[r[edid_g]] = y

    # Append/ensure 'age' header at the end
    header = results_rows[0][:]
    if "age" not in [h.strip().lower() for h in header]:
        header.append("age")
    out = [header]

    # Compute per result row
    for r in results_rows[1:]:
        row = r[:]
        # pad to header length minus 1 (age will be appended)
        if len(row) < len(header)-1:
            row += [""] * (len(header)-1 - len(row))
        a_id = row[aid_r] if aid_r != -1 and aid_r < len(row) else ""
        edid = row[edid_r] if edid_r != -1 and edid_r < len(row) else ""
        age_val = ""
        if a_id in birth_year and edid in start_year:
            age_val = str(start_year[edid] - birth_year[a_id])
        row = row[:len(header)-1] + [age_val]
        out.append(row)

    return out

def build_medal_tally(results_rows, countries_rows, games_rows):
    """
    Build rows for new_medal_tally.csv with exact header:
    edition, edition_id, Country, NOC, number_of_athletes,
    gold_medal_count, silver_medal_count, bronze_medal_count, total_medals
    """
    header_out = ["edition","edition_id","Country","NOC",
                  "number_of_athletes","gold_medal_count",
                  "silver_medal_count","bronze_medal_count","total_medals"]

    if not results_rows:
        return [header_out]

    res_h = header_index_map(results_rows[0])
    ctr_h = header_index_map(countries_rows[0])
    gam_h = header_index_map(games_rows[0])

    # column indices
    edid_r = find_idx(res_h, "edition_id")
    noc_r  = find_idx(res_h, "noc")
    aid_r  = find_idx(res_h, "athlete_id")
    medal_r= find_idx(res_h, "medal")  # expect 'Gold','Silver','Bronze', else blank

    # lookups
    edid_to_edition = {}
    edid_g = find_idx(gam_h, "edition_id")
    edition_g = find_idx(gam_h, "edition")
    if edid_g != -1 and edition_g != -1:
        for r in games_rows[1:]:
            if edid_g < len(r) and edition_g < len(r):
                edid_to_edition[r[edid_g]] = r[edition_g]

    noc_to_country = {}
    noc_c = find_idx(ctr_h, "noc")
    country_c = find_idx(ctr_h, "country")
    if noc_c != -1:
        for r in countries_rows[1:]:
            noc = r[noc_c] if noc_c < len(r) else ""
            country = r[country_c] if country_c != -1 and country_c < len(r) else ""
            if noc:
                noc_to_country[noc] = country

    # aggregate
    groups = {}  # (edition_id, NOC) -> {athletes:set, g:int, s:int, b:int}
    for r in results_rows[1:]:
        if edid_r == -1 or noc_r == -1:
            continue
        edid = r[edid_r] if edid_r < len(r) else ""
        noc  = r[noc_r]  if noc_r  < len(r)  else ""
        if not edid or not noc:
            continue
        key = (edid, noc)
        if key not in groups:
            groups[key] = {"ath": set(), "g":0, "s":0, "b":0}
        # distinct athletes
        if aid_r != -1 and aid_r < len(r) and r[aid_r]:
            groups[key]["ath"].add(r[aid_r])
        # medal counts
        m = (r[medal_r].strip().lower() if medal_r != -1 and medal_r < len(r) and r[medal_r] else "")
        if m == "gold":
            groups[key]["g"] += 1
        elif m == "silver":
            groups[key]["s"] += 1
        elif m == "bronze":
            groups[key]["b"] += 1

    out = [header_out]
    for (edid, noc), agg in groups.items():
        edition = edid_to_edition.get(edid, "")
        country = noc_to_country.get(noc, "")
        g,s,b = agg["g"], agg["s"], agg["b"]
        total = g + s + b
        out.append([edition, edid, country, noc, str(len(agg["ath"])),
                    str(g), str(s), str(b), str(total)])
    return out

# ---------- Main entry ----------

def main():
    # Read originals
    bios     = read_csv_file("olympic_athlete_bio.csv")
    results  = read_csv_file("olympic_athlete_event_results.csv")
    country  = read_csv_file("olympics_country.csv")
    games_in = read_csv_file("olympics_games.csv")

    # 1) Clean/augment games (normalize dates + add 2024/2026)
    games_clean = clean_and_augment_games(games_in)

    # 2) Write bios unchanged for now (de-dup/Paris merge can be layered later)
    write_csv_file("new_olympic_athlete_bio.csv", bios)

    # 3) Add age column to results (per spec) and write out
    results_with_age = add_age_column(results, bios, games_clean)
    write_csv_file("new_olympic_athlete_event_results.csv", results_with_age)

    # 4) Countries (pass-through for now; could append new NOCs if discovered)
    write_csv_file("new_olympics_country.csv", country)

    # 5) Cleaned games
    write_csv_file("new_olympics_games.csv", games_clean)

    # 6) Medal tally
    tally = build_medal_tally(results_with_age, country, games_clean)
    write_csv_file("new_medal_tally.csv", tally)

