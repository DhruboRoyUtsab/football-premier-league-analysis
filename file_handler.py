import csv
import json

from models import Match

FIELDS = ("match_id", "date", "home_team", "away_team",
          "home_goals", "away_goals")


def load_matches(path):
    matches = []
    seen_ids = set()                      
    skipped = 0
    try:
        with open(path, newline="", encoding="utf-8") as f:
            reader = csv.DictReader(f)
            for row in reader:
                try:
                    match = Match.from_dict(row)
                except (KeyError, ValueError, TypeError, AttributeError):
                    skipped += 1          
                    continue
                if match.match_id in seen_ids:
                    skipped += 1          
                    continue
                seen_ids.add(match.match_id)
                matches.append(match)
    except FileNotFoundError:
        print(f"  ! File '{path}' not found. Starting with no records.")
    except (OSError, csv.Error, UnicodeDecodeError) as err:
        print(f"  ! Could not read '{path}': {err}")
    return matches, skipped


def save_matches(path, matches):
    try:
        with open(path, "w", newline="", encoding="utf-8") as f:
            writer = csv.DictWriter(f, fieldnames=FIELDS)
            writer.writeheader()
            for match in matches:
                writer.writerow(match.to_dict())
        return True
    except OSError as err:
        print(f"  ! Could not save to '{path}': {err}")
        return False


def export_summary_json(path, summary):
    try:
        with open(path, "w", encoding="utf-8") as f:
            json.dump(summary, f, indent=4)
        return True
    except (OSError, TypeError) as err:
        print(f"  ! Could not export to '{path}': {err}")
        return False
