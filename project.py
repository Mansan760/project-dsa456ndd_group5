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
import sys

# Config
MAX_ATHLETES = 100000
CHUNK_SIZE = 1000

# Helpers
def read_csv(file_name):
    if not os.path.exists(file_name): return []
    with open(file_name, mode='r', encoding="utf-8-sig") as f:
        return [row for row in csv.reader(f)]

def write_csv(file_name, data):
    with open(file_name, mode='w', newline='', encoding="utf-8-sig") as f:
        csv.writer(f).writerows(data)

def header_map(header):
    return {name.strip().lower(): i for i, name in enumerate(header)}

def find_col(hmap, *names):
    for name in names:
        k = name.strip().lower()
        if k in hmap: return hmap[k]
    return -1

def ensure_col(header, colname):
    hmap = header_map(header)
    if colname.lower() in hmap: return hmap[colname.lower()]
    header.append(colname)
    return len(header) - 1

# Date handling
_DATE_FMT = "%d-%b-%Y"
_DATE_INPUTS = ["%d-%b-%Y", "%Y-%m-%d", "%d/%m/%Y", "%m/%d/%Y", "%d %b %Y"]

def norm_date(s):
    if not s: return ""
    s = s.strip()
    if not s or s.lower() in {"na","null","none"}: return ""
    if s.isdigit() and len(s) == 4: return ""
    for fmt in _DATE_INPUTS:
        try: return datetime.strptime(s, fmt).strftime(_DATE_FMT)
        except: continue
    return ""

def get_year(s):
    try: return datetime.strptime(s, _DATE_FMT).year
    except: return None

# Core functions
def clean_games(rows):
    if not rows: return []
    header = rows[0]
    hmap = header_map(header)
    required = ["edition_id","edition","city","country","start_date","end_date"]
    for col in required:
        if col not in hmap: header.append(col)
    
    out = [header]
    seen = set()
    for row in rows[1:]:
        row = row + [""]*(len(header)-len(row))
        if "start_date" in hmap: row[hmap["start_date"]] = norm_date(row[hmap["start_date"]])
        if "end_date" in hmap: row[hmap["end_date"]] = norm_date(row[hmap["end_date"]])
        if "edition_id" in hmap: seen.add(row[hmap["edition_id"]])
        out.append(row)
    
    new_games = [
        ["2024","Games of the XXXIII Olympiad","Paris","France","26-Jul-2024","11-Aug-2024"],
        ["2026","XXV Olympic Winter Games","Milano-Cortina","Italy","06-Feb-2026","22-Feb-2026"]
    ]
    for game in new_games:
        if game[0] not in seen:
            new_row = [""]*len(header)
            for col, val in zip(required, game):
                if col in hmap: new_row[hmap[col]] = val
            out.append(new_row)
    return out

def merge_athletes(bios, paris):
    if not bios or not paris: return bios, {}
    header = bios[0]
    hmap = header_map(header)
    aid_col = ensure_col(header, "athlete_id")
    name_col = ensure_col(header, "name")
    born_col = ensure_col(header, "born")
    noc_col = ensure_col(header, "noc")
    
    athlete_map = {}
    for row in bios[1:]:
        if len(row) > max(name_col, born_col):
            key = (row[name_col].lower().strip(), norm_date(row[born_col]))
            athlete_map[key] = row[aid_col] if aid_col < len(row) else ""
    
    phmap = header_map(paris[0])
    p_name = find_col(phmap, "name", "full_name")
    p_born = find_col(phmap, "born", "birth_date", "dob")
    p_noc = find_col(phmap, "noc", "team_noc")
    
    next_id = len(bios)
    key_map = {}
    
    for i, row in enumerate(paris[1:MAX_ATHLETES+1]):
        if i % 1000 == 0: print(f"Processed {i} athletes...")
        if len(row) <= max(p_name, p_born): continue
        
        name = row[p_name].lower().strip() if p_name != -1 else ""
        dob = norm_date(row[p_born]) if p_born != -1 else ""
        key = (name, dob)
        
        if key in athlete_map:
            key_map[key] = athlete_map[key]
            continue
            
        new_row = [""]*len(header)
        new_row[aid_col] = str(next_id)
        if name_col != -1: new_row[name_col] = name.title()
        if born_col != -1: new_row[born_col] = dob
        if noc_col != -1 and p_noc != -1 and p_noc < len(row): new_row[noc_col] = row[p_noc]
        
        bios.append(new_row)
        key_map[key] = str(next_id)
        next_id += 1
    
    print("Athlete merge complete.")
    return bios, key_map
def process_teams(teams_rows):
    """Create (edition_id, team_id) -> {athlete_ids} mapping"""
    if not teams_rows: return {}
    th = header_map(teams_rows[0])
    edid = find_col(th, "edition_id")
    team = find_col(th, "team_id")
    aid = find_col(th, "athlete_id")
    
    teams = {}
    for row in teams_rows[1:]:
        if -1 in (edid, team, aid): continue
        key = (row[edid], row[team])
        teams.setdefault(key, set()).add(row[aid])
    return teams

def merge_paris_events(results, paris_events, paris_medals, team_members):
    """Merge Paris events and medals into results"""
    if not results: return results
    
    header = results[0]
    hmap = header_map(header)
    
    # Ensure required columns exist
    cols = {
        'athlete_id': ensure_col(header, "athlete_id"),
        'edition_id': ensure_col(header, "edition_id"),
        'noc': ensure_col(header, "noc"),
        'sport': ensure_col(header, "sport"),
        'event': ensure_col(header, "event"),
        'medal': ensure_col(header, "medal"),
        'is_team': ensure_col(header, "is_team")
    }
    
    out = [header] + [row + [""]*(len(header)-len(row)) for row in results[1:]]
    
    # Merge Paris events
    if paris_events:
        eh = header_map(paris_events[0])
        for row in paris_events[1:]:
            new_row = [""]*len(header)
            for col in cols:
                if col in eh and eh[col] < len(row):
                    new_row[cols[col]] = row[eh[col]]
            out.append(new_row)
    
    # Merge Paris medals (including team expansion)
    if paris_medals:
        mh = header_map(paris_medals[0])
        for row in paris_medals[1:]:
            medal_info = {
                'athlete_id': row[mh['athlete_id']] if 'athlete_id' in mh else "",
                'team_id': row[mh['team_id']] if 'team_id' in mh else "",
                'edition_id': row[mh['edition_id']] if 'edition_id' in mh else "",
                'noc': row[mh['noc']] if 'noc' in mh else "",
                'sport': row[mh['sport']] if 'sport' in mh else "",
                'event': row[mh['event']] if 'event' in mh else "",
                'medal': row[mh['medal']].title() if 'medal' in mh else ""
            }
            
            # Handle team medals
            if medal_info['team_id']:
                team_key = (medal_info['edition_id'], medal_info['team_id'])
                for athlete_id in team_members.get(team_key, set()):
                    new_row = [""]*len(header)
                    new_row[cols['athlete_id']] = athlete_id
                    new_row[cols['edition_id']] = medal_info['edition_id']
                    new_row[cols['noc']] = medal_info['noc']
                    new_row[cols['sport']] = medal_info['sport']
                    new_row[cols['event']] = medal_info['event']
                    new_row[cols['medal']] = medal_info['medal']
                    new_row[cols['is_team']] = "1"
                    out.append(new_row)
            else:
                new_row = [""]*len(header)
                for col in cols:
                    if col in medal_info:
                        new_row[cols[col]] = medal_info[col]
                out.append(new_row)
    
    return out

def update_countries(original_countries, paris_nocs):
    """Merge new NOCs from Paris data into countries list"""
    if not paris_nocs or not original_countries:
        return original_countries
    
    # Get existing NOCs
    hmap = header_map(original_countries[0])
    noc_col = find_col(hmap, "noc")
    existing_nocs = {row[noc_col] for row in original_countries[1:] if noc_col < len(row)}
    
    # Process Paris NOCs
    phmap = header_map(paris_nocs[0])
    p_noc = find_col(phmap, "noc")
    p_country = find_col(phmap, "country")
    
    new_countries = []
    for row in paris_nocs[1:]:
        if len(row) <= max(p_noc, p_country): continue
        noc = row[p_noc]
        country = row[p_country]
        if noc and noc not in existing_nocs:
            new_countries.append([noc, country])
    
    # Merge if new countries found
    if new_countries:
        return original_countries + new_countries
    return original_countries

def add_age(results, bios, games):
    if not results: return []
    header = results[0] + ["age"]
    out = [header]
    
    # Build lookups with None checks
    birth = {}
    if bios:
        bh = header_map(bios[0])
        aid = find_col(bh, "athlete_id", "id")
        born = find_col(bh, "born", "birth_date", "dob")
        for row in bios[1:]:
            if aid != -1 and born != -1 and len(row) > max(aid, born):
                birth_date = norm_date(row[born])
                birth_year = get_year(birth_date) if birth_date else None
                if birth_year:
                    birth[row[aid]] = birth_year
    
    start = {}
    if games:
        gh = header_map(games[0])
        edid = find_col(gh, "edition_id", "edition", "year")
        sdate = find_col(gh, "start_date", "start")
        for row in games[1:]:
            if edid != -1 and sdate != -1 and len(row) > max(edid, sdate):
                start_date = norm_date(row[sdate])
                start_year = get_year(start_date) if start_date else None
                if start_year:
                    start[row[edid]] = start_year
    
    # Add ages with validation
    rh = header_map(results[0])
    rid = find_col(rh, "athlete_id", "id")
    reid = find_col(rh, "edition_id", "edition", "year")
    
    for row in results[1:]:
        age = ""
        if rid != -1 and reid != -1 and len(row) > max(rid, reid):
            aid = row[rid]
            eid = row[reid]
            if aid in birth and eid in start:
                if birth[aid] and start[eid]:  # Both years must exist
                    age = str(start[eid] - birth[aid])
        out.append(row + [age])
    return out

def medal_tally(results, countries, games):
    header = ["edition","edition_id","Country","NOC","athletes","gold","silver","bronze","total"]
    if not results: return [header]
    
    # Build lookups
    editions = {}
    if games:
        gh = header_map(games[0])
        eid = find_col(gh, "edition_id")
        ename = find_col(gh, "edition")
        for row in games[1:]:
            if eid != -1 and ename != -1 and len(row) > max(eid, ename):
                editions[row[eid]] = row[ename]
    
    countries_map = {}
    if countries:
        ch = header_map(countries[0])
        noc = find_col(ch, "noc")
        country = find_col(ch, "country")
        for row in countries[1:]:
            if noc != -1 and len(row) > noc:
                countries_map[row[noc]] = row[country] if country != -1 and country < len(row) else ""
    
    # Process results
    rh = header_map(results[0])
    reid = find_col(rh, "edition_id")
    rnoc = find_col(rh, "noc")
    raid = find_col(rh, "athlete_id")
    rmedal = find_col(rh, "medal")
    
    tally = {}
    for row in results[1:]:
        if len(row) <= max(reid, rnoc, rmedal): continue
        eid = row[reid] if reid != -1 else ""
        noc = row[rnoc] if rnoc != -1 else ""
        medal = row[rmedal].lower() if rmedal != -1 and row[rmedal] else ""
        if not eid or not noc: continue
        
        key = (eid, noc)
        if key not in tally:
            tally[key] = {"athletes":set(), "gold":0, "silver":0, "bronze":0}
        
        if raid != -1 and raid < len(row):
            tally[key]["athletes"].add(row[raid])
        
        if medal == "gold": tally[key]["gold"] += 1
        elif medal == "silver": tally[key]["silver"] += 1
        elif medal == "bronze": tally[key]["bronze"] += 1
    
    # Generate output
    out = [header]
    for (eid, noc), counts in tally.items():
        out.append([
            editions.get(eid, ""),
            eid,
            countries_map.get(noc, ""),
            noc,
            str(len(counts["athletes"])),
            str(counts["gold"]),
            str(counts["silver"]),
            str(counts["bronze"]),
            str(counts["gold"] + counts["silver"] + counts["bronze"])
        ])
    return out

def main():
    print("Starting Olympic data processing...")
    
    # ===== 1. LOAD ALL DATA FILES =====
    print("\nLoading files:")
    print("- Original bios...")
    bios = read_csv("olympic_athlete_bio.csv")
    print("- Original results...")
    results = read_csv("olympic_athlete_event_results.csv")
    print("- Countries...")
    countries = read_csv("olympics_country.csv")
    print("- Games...")
    games = read_csv("olympics_games.csv")
    
    print("\nLoading Paris files:")
    print("- Paris athletes...")
    p_athletes = read_csv("paris/athletes.csv")
    print("- Paris events...")
    p_events = read_csv("paris/events.csv")
    print("- Paris medals...")
    p_medals = read_csv("paris/medallists.csv")
    print("- Paris teams...")
    p_teams = read_csv("paris/teams.csv")
    print("- Paris NOCs...")
    p_nocs = read_csv("paris/nocs.csv")

    # ===== 2. PROCESS CORE DATA =====
    print("\nProcessing games data...")
    games_clean = clean_games(games)
    write_csv("new_olympics_games.csv", games_clean)

    # ===== 3. MERGE PARIS DATA =====
    print("\nMerging Paris data:")
    print("- Athletes...")
    bios_merged, athlete_map = merge_athletes(bios, p_athletes)
    write_csv("new_olympic_athlete_bio.csv", bios_merged)
    
    print("- Teams...")
    team_members = process_teams(p_teams)
    
    print("- Events & Medals...")
    results_merged = merge_paris_events(results, p_events, p_medals, team_members)
    
    print("- Countries/NOCs...")
    countries_merged = update_countries(countries, p_nocs)
    write_csv("new_olympics_country.csv", countries_merged)

    # ===== 4. FINAL PROCESSING =====
    print("\nFinal processing:")
    print("- Adding age column...")
    results_with_age = add_age(results_merged, bios_merged, games_clean)
    write_csv("new_olympic_athlete_event_results.csv", results_with_age)
    
    print("- Generating medal tally...")
    tally = medal_tally(results_with_age, countries_merged, games_clean)
    write_csv("new_medal_tally.csv", tally)

    # ===== 5. COMPLETION =====
    print("\nProcessing complete! Created:")
    print("- new_olympics_games.csv (with Paris 2024)")
    print("- new_olympic_athlete_bio.csv (merged Paris athletes)")
    print("- new_olympic_athlete_event_results.csv (with Paris events/medals)")
    print("- new_olympics_country.csv (updated with new NOCs)")
    print("- new_medal_tally.csv (includes Paris 2024 results)")

if __name__ == "__main__":
    main()
