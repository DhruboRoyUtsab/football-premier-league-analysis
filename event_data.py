import csv
import os
from datetime import date, timedelta

from models import DATE_FORMAT, Match

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
EVENTS_FILE = os.path.join(BASE_DIR, "data", "data.csv")

FIRST_MATCHWEEK = date(2020, 9, 12)
MATCHES_PER_WEEK = 10

TEAM_IDS = {
    "13": "Arsenal",
    "14": "Leicester City",
    "15": "Chelsea",
    "18": "Southampton",
    "19": "Leeds United",
    "23": "Newcastle United",
    "24": "Aston Villa",
    "26": "Liverpool",
    "29": "West Ham United",
    "30": "Tottenham Hotspur",
    "31": "Everton",
    "32": "Manchester United",
    "161": "Wolverhampton Wanderers",
    "162": "Crystal Palace",
    "163": "Sheffield United",
    "167": "Manchester City",
    "170": "Fulham",
    "175": "West Bromwich Albion",
    "184": "Burnley",
    "211": "Brighton",
}

STAT_NAMES = ("shots", "on_target", "passes", "passes_ok", "corners")
BLOCKED = "'displayName': 'Blocked'}"


def read_event_matches(path=EVENTS_FILE):
    matches = []
    with open(path, newline="", encoding="utf-8", errors="replace") as f:
        reader = csv.reader(f)
        header = next(reader)
        col = {name: i for i, name in enumerate(header)}
        i_index, i_id, i_team = col[""], col["id"], col["teamId"]
        i_period = col["period_displayName"]
        i_goal, i_own = col["isGoal"], col["isOwnGoal"]
        i_type, i_outcome = col["type_displayName"], col["outcomeType_displayName"]
        i_shot, i_qual = col["isShot"], col["qualifiers"]

        current, previous = None, None
        for row in reader:
            index = int(row[i_index])
            if previous is None or index <= previous:
                if current is not None:
                    matches.append(_finish(current))
                current = {"first_id": int(row[i_id]), "teams": [],
                           "pre_match": [], "goals": [], "stats": {}}
            previous = index
            team = row[i_team]
            if team not in current["teams"]:
                current["teams"].append(team)
            if row[i_period] == "PreMatch":
                current["pre_match"].append(team)
            own_goal = row[i_own].upper() == "TRUE"
            if row[i_goal].upper() == "TRUE":
                current["goals"].append((team, own_goal))
            stats = current["stats"].setdefault(team, dict.fromkeys(STAT_NAMES, 0))
            is_shot = row[i_shot].upper() == "TRUE" and not own_goal
            _count(stats, row[i_type], row[i_outcome] == "Successful",
                   is_shot, row[i_qual])
        if current is not None:
            matches.append(_finish(current))
    return matches


def _count(stats, kind, successful, is_shot, qualifiers):
    if is_shot:
        stats["shots"] += 1
        if kind == "Goal" or (kind == "SavedShot" and BLOCKED not in qualifiers):
            stats["on_target"] += 1
    elif kind == "Pass":
        stats["passes"] += 1
        stats["passes_ok"] += successful
    elif kind == "CornerAwarded" and successful:
        stats["corners"] += 1


def _finish(m):
    teams = m["teams"]
    if len(teams) != 2:
        raise ValueError(f"expected 2 teams in a match, found {len(teams)}")
    unknown = [t for t in teams if t not in TEAM_IDS]
    if unknown:
        raise ValueError(f"unknown team id(s): {', '.join(unknown)}")

    home = m["pre_match"][0] if m["pre_match"] else teams[0]
    away = teams[1] if home == teams[0] else teams[0]
    goals = {home: 0, away: 0}
    for team, own_goal in m["goals"]:
        if own_goal:
            team = away if team == home else home
        goals[team] += 1
    return {"first_id": m["first_id"],
            "home": TEAM_IDS[home], "away": TEAM_IDS[away],
            "home_goals": goals[home], "away_goals": goals[away],
            "home_stats": m["stats"][home], "away_stats": m["stats"][away]}


def build_matches(events_path=EVENTS_FILE):
    found = sorted(read_event_matches(events_path),
                   key=lambda m: m["first_id"])
    matches = []
    for i, m in enumerate(found):
        week = FIRST_MATCHWEEK + timedelta(weeks=i // MATCHES_PER_WEEK)
        matches.append(Match(i + 1, week.strftime(DATE_FORMAT),
                             m["home"], m["away"],
                             m["home_goals"], m["away_goals"]))
    return matches

