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
import os

# ---------- CSV helpers ----------

def read_csv_file(file_name):
    """Return rows (list[list[str]]). First row is header. Empty list if file missing."""
    if not os.path.exists(file_name):
        return []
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
    """Return index of the first candidate (case-insensitive) present in header map, else -1."""
    for c in candidates:
        k = c.strip().lower()
        if k in hmap:
            return hmap[k]
    return -1

def ensure_col(header, colname):
    """Ensure a column exists; return index."""
    hmap = header_index_map(header)
    if colname.lower() in hmap:
        return hmap[colname.lower()]
    header.append(colname)
    return len(header) - 1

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
    if s.isdigit() and len(s) == 4:  # year-only -> blank
        return ""
    for fmt in _CANDIDATE_INPUT_FORMATS:
        try:
            dt = datetime.strptime(s, fmt)
            return dt.strftime(_FMT_OUT)
        except Exception:
            pass
    # ranges handled by caller
    for sep in ("–", "—", "-", " to "):
        if sep in s and len(s.split(sep)) == 2:
            return ""
    return ""

def year_from_ddMonYYYY(s):
    """Return int year from dd-Mon-yyyy, or None."""
    try:
        return datetime.strptime(s, _FMT_OUT).year
    except Exception:
        return None

def normalize_name(s):
    if not s:
        return ""
    return " ".join(s.split()).strip()

# ---------- Games cleaning ----------

def clean_and_augment_games(games_rows):
    """
    Normalize start/end dates, ensure 2024 & 2026 exist.
    Expected cols: edition_id, edition, city, country, start_date, end_date
    """
    if not games_rows:
        return games_rows
    header = games_rows[0][:]
    hmap = header_index_map(header)
    # ensure required columns exist
    for needed in ["edition_id","edition","city","country","start_date","end_date"]:
        if needed not in hmap:
            header.append(needed)
            hmap = header_index_map(header)

    out = [header]
    seen_editions = set()

    start_i = find_idx(hmap, "start_date")
    end_i   = find_idx(hmap, "end_date")
    edid_i  = find_idx(hmap, "edition_id")

    for r in games_rows[1:]:
        row = r[:] + [""] * max(0, len(header) - len(r))
        if start_i != -1:
            row[start_i] = to_ddMonYYYY(row[start_i])
        if end_i != -1:
            row[end_i] = to_ddMonYYYY(row[end_i])
        if edid_i != -1 and edid_i < len(row):
            seen_editions.add(row[edid_i])
        out.append(row)

    additions = [
        ["2024", "Games of the XXXIII Olympiad", "Paris", "France",
         "26-Jul-2024", "11-Aug-2024"],
        ["2026", "XXV Olympic Winter Games", "Milano-Cortina", "Italy",
         "06-Feb-2026", "22-Feb-2026"],
    ]
    # indices (recompute in case header changed)
    hmap = header_index_map(header)
    edid_i  = find_idx(hmap, "edition_id")
    edition = find_idx(hmap, "edition")
    city    = find_idx(hmap, "city")
    country = find_idx(hmap, "country")
    start_i = find_idx(hmap, "start_date")
    end_i   = find_idx(hmap, "end_date")

    for a in additions:
        edid = a[0]
        if edid_i == -1 or edid not in seen_editions:
            row = [""] * len(header)
            if edid_i != -1:  row[edid_i]  = a[0]
            if edition != -1: row[edition] = a[1]
            if city != -1:    row[city]    = a[2]
            if country != -1: row[country] = a[3]
            if start_i != -1: row[start_i] = a[4]
            if end_i != -1:   row[end_i]   = a[5]
            out.append(row)

    return out

# ---------- Age column on results ----------

def add_age_column(results_rows, bio_rows, games_rows):
    """
    Add 'age' column to results; age = start_year - birth_year.
    If DOB or start_date missing -> ''.
    """
    if not results_rows:
        return results_rows

    # Build lookups
    bio_h  = header_index_map(bio_rows[0]) if bio_rows else {}
    res_h  = header_index_map(results_rows[0])
    game_h = header_index_map(games_rows[0]) if games_rows else {}

    aid_b  = find_idx(bio_h, "athlete_id","id")
    born_b = find_idx(bio_h, "born","birth_date","dob")

    aid_r  = find_idx(res_h, "athlete_id","id")
    edid_r = find_idx(res_h, "edition_id","edition","year")

    edid_g = find_idx(game_h, "edition_id","edition","year")
    start_g= find_idx(game_h, "start_date","start")

    # athlete_id -> birth year
    birth_year = {}
    if bio_rows:
        for r in bio_rows[1:]:
            if aid_b == -1 or born_b == -1: continue
            if aid_b >= len(r) or born_b >= len(r): continue
            y = year_from_ddMonYYYY(to_ddMonYYYY(r[born_b]))
            if y is not None:
                birth_year[r[aid_b]] = y

    # edition_id -> start year
    start_year = {}
    if games_rows:
        for r in games_rows[1:]:
            if edid_g == -1 or start_g == -1: continue
            if edid_g >= len(r) or start_g >= len(r): continue
            y = year_from_ddMonYYYY(to_ddMonYYYY(r[start_g]))
            if y is not None:
                start_year[r[edid_g]] = y

    # ensure 'age' header at end
    header = results_rows[0][:]
    if "age" not in [h.strip().lower() for h in header]:
        header.append("age")
    out = [header]

    for r in results_rows[1:]:
        row = r[:]
        # pad to header length-1 (age appended)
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

# ---------- Paris MERGE (defensive against unknown headers) ----------

def index_bios(bios_rows):
    """Build indices & find columns used in bios."""
    if not bios_rows:
        return {}, {}, {}
    header = bios_rows[0]
    hmap = header_index_map(header)
    cols = {
        "athlete_id": find_idx(hmap, "athlete_id","id"),
        "name":       find_idx(hmap, "name","full_name","athlete"),
        "born":       find_idx(hmap, "born","birth_date","dob"),
        "noc":        find_idx(hmap, "noc","team_noc","country_noc"),
    }
    by_key = {}
    by_id  = {}
    for r in bios_rows[1:]:
        a_id = r[cols["athlete_id"]] if cols["athlete_id"] != -1 and cols["athlete_id"] < len(r) else ""
        name = normalize_name(r[cols["name"]]) if cols["name"] != -1 and cols["name"] < len(r) else ""
        dob  = to_ddMonYYYY(r[cols["born"]]) if cols["born"] != -1 and cols["born"] < len(r) else ""
        key = (name.lower(), dob)
        if a_id:
            by_id[a_id] = r
        by_key[key] = r
    return cols, by_key, by_id

def next_athlete_id(bios_rows, col_idx):
    """Return next numeric athlete_id as string; fall back to count+1 if needed."""
    if not bios_rows or col_idx == -1:
        return None
    mx = 0
    for r in bios_rows[1:]:
        try:
            mx = max(mx, int(r[col_idx]))
        except Exception:
            pass
    return str(mx + 1 if mx > 0 else len(bios_rows))

def merge_paris_athletes(bios_rows, paris_athletes_rows):
    """
    Append new athletes from paris/athletes.csv into bios using (name, born) key.
    Returns (updated_bios_rows, map_name_dob_to_athlete_id).
    """
    if not bios_rows or not paris_athletes_rows:
        return bios_rows, {}

    bios_header = bios_rows[0][:]
    bios_cols, bios_by_key, _ = index_bios(bios_rows)

    # Ensure key columns exist in bios
    aid_i  = ensure_col(bios_header, "athlete_id") if bios_cols["athlete_id"] == -1 else bios_cols["athlete_id"]
    name_i = ensure_col(bios_header, "name")       if bios_cols["name"] == -1       else bios_cols["name"]
    born_i = ensure_col(bios_header, "born")       if bios_cols["born"] == -1       else bios_cols["born"]
    noc_i  = ensure_col(bios_header, "noc")        if bios_cols["noc"] == -1        else bios_cols["noc"]

    # Rebuild if header changed
    if bios_header != bios_rows[0]:
        bios_rows = [bios_header] + [r + [""] * (len(bios_header)-len(r)) for r in bios_rows[1:]]
        bios_cols, bios_by_key, _ = index_bios(bios_rows)
        aid_i  = bios_cols["athlete_id"]
        name_i = bios_cols["name"]
        born_i = bios_cols["born"]
        noc_i  = bios_cols["noc"]

    # Paris athletes header
    ph = header_index_map(paris_athletes_rows[0])
    p_name = find_idx(ph, "name","full_name","athlete")
    p_born = find_idx(ph, "born","birth_date","dob")
    p_noc  = find_idx(ph, "noc","team_noc","country_noc")

    key_to_id = {}

    for r in paris_athletes_rows[1:]:
        name = normalize_name(r[p_name]) if p_name != -1 and p_name < len(r) else ""
        dob  = to_ddMonYYYY(r[p_born])   if p_born != -1 and p_born < len(r) else ""
        noc  = (r[p_noc].strip() if p_noc != -1 and p_noc < len(r) else "")
        key  = (name.lower(), dob)
        if key in bios_by_key:
            # existing
            a_id = bios_by_key[key][aid_i]
            key_to_id[key] = a_id
            continue
        # new row
        a_id = next_athlete_id(bios_rows, aid_i) or str(len(bios_rows))
        row = [""] * len(bios_header)
        row[aid_i]  = a_id
        row[name_i] = name
        row[born_i] = dob
        if noc_i != -1:
            row[noc_i] = noc
        bios_rows.append(row)
        bios_by_key[key] = row
        key_to_id[key] = a_id

    return bios_rows, key_to_id

def build_team_members(paris_teams_rows, bios_rows):
    """
    Build (edition_id, team_id) -> set(athlete_id). Tries multiple column names.
    """
    members = {}
    if not paris_teams_rows:
        return members
    th = header_index_map(paris_teams_rows[0])
    edid = find_idx(th, "edition_id","edition","year")
    team = find_idx(th, "team_id","team")
    aid  = find_idx(th, "athlete_id","id","athleteid")

    for r in paris_teams_rows[1:]:
        if edid == -1 or team == -1 or aid == -1: 
            continue
        e = r[edid] if edid < len(r) else ""
        t = r[team] if team < len(r) else ""
        a = r[aid]  if aid  < len(r) else ""
        if not e or not t or not a:
            continue
        key = (e, t)
        if key not in members:
            members[key] = set()
        members[key].add(a)
    return members

def merge_paris_events(results_rows, paris_events_rows, paris_medallists_rows, team_members):
    """
    Append Paris events/medals into results (best-effort).
    We try to fill at least: athlete_id, edition_id, noc, sport, event, medal.
    If a required column is missing on the target results file, we skip that field.
    """
    if not results_rows:
        return results_rows
    header = results_rows[0][:]
    hmap   = header_index_map(header)

    # Ensure target columns exist (if your schema differs, adjust here)
    a_i   = ensure_col(header, "athlete_id")
    ed_i  = ensure_col(header, "edition_id")
    noc_i = ensure_col(header, "noc")
    sp_i  = ensure_col(header, "sport")
    ev_i  = ensure_col(header, "event")
    md_i  = ensure_col(header, "medal")

    out = [header] + [r + [""]*(len(header)-len(r)) for r in results_rows[1:]]

    # Build quick duplicate guard (athlete_id + edition_id + sport + event)
    existing = set()
    for r in out[1:]:
        key = (r[a_i], r[ed_i], r[sp_i], r[ev_i])
        existing.add(key)

    # Paris events header mapping
    pe = paris_events_rows
    if pe:
        eh = header_index_map(pe[0])
        pe_aid = find_idx(eh, "athlete_id","id","athleteid")
        pe_ed  = find_idx(eh, "edition_id","edition","year")
        pe_noc = find_idx(eh, "noc","team_noc")
        pe_sp  = find_idx(eh, "sport","discipline")
        pe_ev  = find_idx(eh, "event","event_name")
        pe_tid = find_idx(eh, "team_id","team")
    else:
        eh = {}
        pe_aid=pe_ed=pe_noc=pe_sp=pe_ev=pe_tid=-1

    # Medallists header mapping
    pm = paris_medallists_rows
    medals_for = []  # (athlete_id, edition_id, noc, sport, event, medal)
    if pm:
        mh = header_index_map(pm[0])
        m_aid = find_idx(mh, "athlete_id","id","athleteid")
        m_tid = find_idx(mh, "team_id","team")
        m_ed  = find_idx(mh, "edition_id","edition","year")
        m_noc = find_idx(mh, "noc","team_noc")
        m_sp  = find_idx(mh, "sport","discipline")
        m_ev  = find_idx(mh, "event","event_name")
        m_md  = find_idx(mh, "medal","medal_type")
        for r in pm[1:]:
            medal = r[m_md].strip().title() if m_md != -1 and m_md < len(r) and r[m_md] else ""
            ed    = r[m_ed] if m_ed != -1 and m_ed < len(r) else ""
            noc   = r[m_noc] if m_noc != -1 and m_noc < len(r) else ""
            sp    = r[m_sp] if m_sp != -1 and m_sp < len(r) else ""
            ev    = r[m_ev] if m_ev != -1 and m_ev < len(r) else ""
            if m_aid != -1 and m_aid < len(r) and r[m_aid]:
                # individual medal
                medals_for.append((r[m_aid], ed, noc, sp, ev, medal))
            elif m_tid != -1 and m_tid < len(r) and r[m_tid]:
                # team medal -> expand via team_members
                key = (ed, r[m_tid])
                for aid in team_members.get(key, set()):
                    medals_for.append((aid, ed, noc, sp, ev, medal))

    # Helper to append a row if not duplicate
    def append_row(aid, ed, noc, sp, ev, medal):
        key = (aid, ed, sp, ev)
        if not aid or not ed or key in existing:
            return
        row = [""] * len(header)
        row[a_i]   = aid
        row[ed_i]  = ed
        row[noc_i] = noc
        row[sp_i]  = sp
        row[ev_i]  = ev
        row[md_i]  = medal
        out.append(row)
        existing.add(key)

    # 1) Append event rows (without medals) so participation exists
    if pe:
        for r in pe[1:]:
            aid = r[pe_aid] if pe_aid != -1 and pe_aid < len(r) else ""
            ed  = r[pe_ed]  if pe_ed  != -1 and pe_ed  < len(r) else ""
            noc = r[pe_noc] if pe_noc != -1 and pe_noc < len(r) else ""
            sp  = r[pe_sp]  if pe_sp  != -1 and pe_sp  < len(r) else ""
            ev  = r[pe_ev]  if pe_ev  != -1 and pe_ev  < len(r) else ""
            append_row(aid, ed, noc, sp, ev, "")

    # 2) Overlay medals (or insert if not already present)
    for (aid, ed, noc, sp, ev, medal) in medals_for:
        key = (aid, ed, sp, ev)
        if key in existing:
            # set medal on existing row
            for i in range(1, len(out)):
                rr = out[i]
                if rr[a_i] == aid and rr[ed_i] == ed and rr[sp_i] == sp and rr[ev_i] == ev:
                    rr[md_i] = medal
                    break
        else:
            append_row(aid, ed, noc, sp, ev, medal)

    return out

# ---------- Medal Tally ----------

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
    ctr_h = header_index_map(countries_rows[0]) if countries_rows else {}
    gam_h = header_index_map(games_rows[0])     if games_rows else {}

    edid_r = find_idx(res_h, "edition_id","edition","year")
    noc_r  = find_idx(res_h, "noc","team_noc")
    aid_r  = find_idx(res_h, "athlete_id","id")
    medal_r= find_idx(res_h, "medal","medal_type")

    edid_to_edition = {}
    if games_rows:
        edid_g = find_idx(gam_h, "edition_id","edition","year")
        edition_g = find_idx(gam_h, "edition")
        for r in games_rows[1:]:
            if edid_g != -1 and edition_g != -1 and edid_g < len(r) and edition_g < len(r):
                edid_to_edition[r[edid_g]] = r[edition_g]

    noc_to_country = {}
    if countries_rows:
        noc_c = find_idx(ctr_h, "noc")
        country_c = find_idx(ctr_h, "country")
        for r in countries_rows[1:]:
            if noc_c != -1 and noc_c < len(r):
                noc = r[noc_c]
                country = r[country_c] if country_c != -1 and country_c < len(r) else ""
                if noc:
                    noc_to_country[noc] = country

    groups = {}  # (edition_id, NOC) -> {ath:set, g:int, s:int, b:int}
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
        if aid_r != -1 and aid_r < len(r) and r[aid_r]:
            groups[key]["ath"].add(r[aid_r])
        m = (r[medal_r].strip().lower() if medal_r != -1 and medal_r < len(r) and r[medal_r] else "")
        if m == "gold":   groups[key]["g"] += 1
        elif m == "silver": groups[key]["s"] += 1
        elif m == "bronze": groups[key]["b"] += 1

    out = [header_out]
    for (edid, noc), agg in groups.items():
        edition = edid_to_edition.get(edid, "")
        country = noc_to_country.get(noc, "")
        g,s,b = agg["g"], agg["s"], agg["b"]
        total = g + s + b
        out.append([edition, edid, country, noc, str(len(agg["ath"])),
                    str(g), str(s), str(b), str(total)])
    return out

# ---------- Main ----------

def main():
    # Originals
    bios     = read_csv_file("olympic_athlete_bio.csv")
    results  = read_csv_file("olympic_athlete_event_results.csv")
    countries= read_csv_file("olympics_country.csv")
    games_in = read_csv_file("olympics_games.csv")

    # Paris (may or may not exist)
    p_athletes   = read_csv_file(os.path.join("paris","athletes.csv"))
    p_events     = read_csv_file(os.path.join("paris","events.csv"))
    p_medal      = read_csv_file(os.path.join("paris","medallists.csv"))
    p_teams      = read_csv_file(os.path.join("paris","teams.csv"))

    # 1) Clean/augment games (normalize + add 2024/2026)
    games = clean_and_augment_games(games_in)

    # 2) Merge Paris athletes into bios (by name+born)
    bios_merged, name_dob_to_id = merge_paris_athletes(bios, p_athletes)
    write_csv_file("new_olympic_athlete_bio.csv", bios_merged)

    # 3) Merge Paris events + medals (best-effort) into results
    members = build_team_members(p_teams, bios_merged)
    results_merged = merge_paris_events(results, p_events, p_medal, members)

    # 4) Add age column
    results_with_age = add_age_column(results_merged, bios_merged, games)
    write_csv_file("new_olympic_athlete_event_results.csv", results_with_age)

    # 5) Countries (pass-through; you can extend by adding new NOCs if needed)
    write_csv_file("new_olympics_country.csv", countries)

    # 6) Cleaned games
    write_csv_file("new_olympics_games.csv", games)

    # 7) Medal tally
    tally = build_medal_tally(results_with_age, countries, games)
    write_csv_file("new_medal_tally.csv", tally)