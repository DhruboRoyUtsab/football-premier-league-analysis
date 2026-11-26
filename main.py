import os

import analysis
import file_handler
import validation
from manager import LeagueManager
from models import CLUBS, MAX_GOALS, Match

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
SUMMARY_FILE = os.path.join(BASE_DIR, "data", "summary.json")


MENU_OPTIONS = (
    ("1", "Add a match"),
    ("2", "View all matches"),
    ("3", "Search matches (by club / date)"),
    ("4", "Update a match"),
    ("5", "Delete a match"),
    ("6", "League table"),
    ("7", "Goal statistics (NumPy)"),
    ("8", "Home vs away analysis (NumPy)"),
    ("9", "Club summary and form"),
    ("10", "Head-to-head"),
    ("11", "Best attacks and defences"),
    ("12", "Export summary to JSON"),
    ("13", "Reload matches from data.csv"),
    ("0", "Exit"),
)


def show_menu():
    print("\n" + "=" * 46)
    print("   PREMIER LEAGUE DATA ANALYSIS")
    print("=" * 46)
    for key, label in MENU_OPTIONS:
        print(f" {key:>2}. {label}")


def print_matches(matches):
    if not matches:
        print("  No matches found.")
        return
    for m in matches:
        print("  " + str(m))
    print(f"  ({len(matches)} match(es))")


def add_match(manager):
    match_id = manager.next_id()
    date = validation.read_date("Date (YYYY-MM-DD): ")
    home = validation.read_team("Home team: ", CLUBS)
    away = validation.read_team("Away team: ", CLUBS, exclude=home)
    hg = validation.read_int(f"{home} goals: ", 0, MAX_GOALS)
    ag = validation.read_int(f"{away} goals: ", 0, MAX_GOALS)
    try:
        manager.add_match(Match(match_id, date, home, away, hg, ag))
        print(f"  Match #{match_id} added.")
    except ValueError as err:
        print(f"  ! {err}")


def view_matches(manager):
    print_matches(manager.matches)


def search_matches(manager):
    team = validation.read_team("Club (Enter to skip): ", CLUBS,
                                allow_blank=True)
    date = validation.read_date("Date (Enter to skip): ", allow_blank=True)
    print_matches(manager.search(team, date))


def update_match(manager):
    match_id = validation.read_int("Match ID to update: ", 1)
    match = manager.find_by_id(match_id)
    if match is None:
        print("  ! Match not found.")
        return
    print("  Current: " + str(match))
    print("  (press Enter to keep the current value)")
    date = validation.read_date("New date: ", allow_blank=True)
    hg = validation.read_int("New home goals: ", 0, MAX_GOALS,
                             allow_blank=True)
    ag = validation.read_int("New away goals: ", 0, MAX_GOALS,
                             allow_blank=True)
    manager.update_match(match_id, date, hg, ag)
    print("  Updated: " + str(match))


def delete_match(manager):
    match_id = validation.read_int("Match ID to delete: ", 1)
    match = manager.find_by_id(match_id)
    if match is None:
        print("  ! Match not found.")
        return
    confirm = input(f"  Delete '{match}'? (y/n): ").strip().lower()
    if confirm == "y":
        manager.delete_match(match_id)
        print("  Deleted.")
    else:
        print("  Cancelled.")


def show_table(manager):
    table = analysis.build_league_table(manager.matches)
    if not table:
        print("  No data to build a table.")
        return

    print(f"\n  {'Pos':<4}{'Club':<26}{'P':>3}{'W':>3}{'D':>3}{'L':>3}"
          f"{'GF':>4}{'GA':>4}{'GD':>4}{'Pts':>5}")
    print("  " + "-" * 59)

    pos = 1
    for team in table:
        name, p, w, d, l, gf, ga, gd, pts = team.to_tuple()
        print(f"  {pos:<4}{name:<26}{p:>3}{w:>3}{d:>3}{l:>3}"
              f"{gf:>4}{ga:>4}{gd:>+4}{pts:>5}")
        pos += 1
        
def show_goal_stats(manager):
    stats = analysis.goal_statistics(manager.matches)
    if stats is None:
        print("  No data.")
        return
    print(f"  Matches played        : {stats['matches']}")
    print(f"  Total goals           : {stats['total_goals']}")
    print(f"  Average goals / match : {stats['average_goals']}")
    print(f"  Median goals / match  : {stats['median_goals']}")
    print(f"  Standard deviation    : {stats['std_dev']}")
    print(f"  Fewest / most goals   : {stats['min_goals']} / "
          f"{stats['max_goals']}")
    print(f"  Highest scoring match : {stats['highest_scoring_match']}")


def show_home_away(manager):
    res = analysis.home_away_analysis(manager.matches)
    if res is None:
        print("  No data.")
        return
    print(f"  Home wins : {res['home_win_pct']}%")
    print(f"  Draws     : {res['draw_pct']}%")
    print(f"  Away wins : {res['away_win_pct']}%")
    print(f"  Avg home goals: {res['avg_home_goals']}   "
          f"Avg away goals: {res['avg_away_goals']}")


def show_team_summary(manager):
    team = validation.read_team("Club: ", CLUBS)
    res = analysis.team_summary(manager.matches, team)
    if res is None:
        print(f"  No matches recorded for {team}.")
        return
    print(f"  {team}: played {res['played']}, scored {res['goals_for']} "
          f"({res['avg_scored']}/match), conceded {res['goals_against']} "
          f"({res['avg_conceded']}/match)")
    print(f"  Clean sheets: {res['clean_sheets']}   "
          f"Failed to score: {res['failed_to_score']}   "
          f"Form (last 5): {res['form']}")


def show_head_to_head(manager):
    a = validation.read_team("First club: ", CLUBS)
    b = validation.read_team("Second club: ", CLUBS, exclude=a)
    rec = analysis.head_to_head(manager.matches, a, b)
    if rec["games"] == 0:
        print(f"  {a} and {b} have not met in the recorded data.")
        return
    print(f"  Games: {rec['games']}   {a} wins: {rec[a]}   "
          f"{b} wins: {rec[b]}   Draws: {rec['draws']}")
    print(f"  Goals: {a} {rec['goals_' + a]} - {rec['goals_' + b]} {b}")


def show_best_teams(manager):
    table = analysis.build_league_table(manager.matches)
    attacks, defences = analysis.top_attacks_defences(table)
    print("  Best attacks (goals scored):")
    for club, goals in attacks:
        print(f"    {club:<26}{goals}")
    print("  Best defences (goals conceded):")
    for club, goals in defences:
        print(f"    {club:<26}{goals}")


def export_summary(manager):
    summary = analysis.build_summary_dict(manager.matches)
    if not summary:
        print("  No data to export.")
    elif file_handler.export_summary_json(SUMMARY_FILE, summary):
        print(f"  Summary exported to {SUMMARY_FILE}")


def reload_from_events(manager):
    confirm = input("  Reload all matches from data.csv? Your changes this "
                    "session will be lost. (y/n): ").strip().lower()
    if confirm != "y":
        print("  Cancelled.")
        return
    print(f"  Reloaded {manager.load()} match(es) from data.csv.")


ACTIONS = {
    "1": add_match, "2": view_matches, "3": search_matches,
    "4": update_match, "5": delete_match, "6": show_table,
    "7": show_goal_stats, "8": show_home_away, "9": show_team_summary,
    "10": show_head_to_head, "11": show_best_teams,
    "12": export_summary, "13": reload_from_events,
}


def main():
    manager = LeagueManager()
    try:
        count = manager.load()
    except (OSError, ValueError, KeyError) as err:
        print(f"  ! Could not read data.csv: {err}")
        return
    print(f"Loaded {count} match(es) from data.csv.")
    print("  (Changes you make last for this session only.)")

    while True:                                   
        show_menu()
        try:
            choice = input("Choose an option: ").strip()
        except (KeyboardInterrupt, EOFError):
            choice = "0"                         
            print()
        if choice == "0":
            print("Goodbye!")
            break
        action = ACTIONS.get(choice)
        if action is None:
            print("  ! Invalid option. Please choose from the menu.")
            continue
        try:
            action(manager)
        except (KeyboardInterrupt, EOFError):
            print("\n  Action cancelled.")
        except Exception as err:                  
            print(f"  ! Unexpected error: {err}")


if __name__ == "__main__":
    main()
