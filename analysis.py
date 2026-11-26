import numpy as np

from models import TeamStats


def build_league_table(matches):
    table = {}                                    
    for m in matches:
        home = table.setdefault(m.home_team, TeamStats(m.home_team))
        away = table.setdefault(m.away_team, TeamStats(m.away_team))
        home.add_result(m.home_goals, m.away_goals)
        away.add_result(m.away_goals, m.home_goals)
    return sorted(table.values(),
                  key=lambda t: (-t.points, -t.goal_difference,
                                 -t.goals_for, t.name))


def goal_statistics(matches):
    if not matches:
        return None
    totals = np.array([m.total_goals() for m in matches])
    best = int(np.argmax(totals))                
    return {
        "matches": int(totals.size),
        "total_goals": int(np.sum(totals)),
        "average_goals": round(float(np.mean(totals)), 2),
        "median_goals": float(np.median(totals)),
        "std_dev": round(float(np.std(totals)), 2),
        "min_goals": int(np.min(totals)),
        "max_goals": int(np.max(totals)),
        "highest_scoring_match": matches[best],
    }


def home_away_analysis(matches):
    if not matches:
        return None
    home = np.array([m.home_goals for m in matches])
    away = np.array([m.away_goals for m in matches])
    n = len(matches)
    return {
        "home_win_pct": round(float(np.sum(home > away)) / n * 100, 1),
        "draw_pct": round(float(np.sum(home == away)) / n * 100, 1),
        "away_win_pct": round(float(np.sum(home < away)) / n * 100, 1),
        "avg_home_goals": round(float(np.mean(home)), 2),
        "avg_away_goals": round(float(np.mean(away)), 2),
    }


def team_summary(matches, team):
    played = [m for m in matches if m.involves(team)]
    if not played:
        return None
    scored = np.array([m.home_goals if m.home_team == team else m.away_goals
                       for m in played])
    conceded = np.array([m.away_goals if m.home_team == team else m.home_goals
                         for m in played])
    return {
        "played": len(played),
        "goals_for": int(scored.sum()),
        "goals_against": int(conceded.sum()),
        "avg_scored": round(float(scored.mean()), 2),
        "avg_conceded": round(float(conceded.mean()), 2),
        "clean_sheets": int(np.sum(conceded == 0)),
        "failed_to_score": int(np.sum(scored == 0)),
        "form": team_form(matches, team),
    }


def team_form(matches, team, n=5):
    played = sorted((m for m in matches if m.involves(team)),
                    key=lambda m: (m.date, m.match_id))[-n:]
    letters = []
    for m in played:
        diff = m.home_goals - m.away_goals
        if m.away_team == team:
            diff = -diff
        letters.append("W" if diff > 0 else "L" if diff < 0 else "D")
    return "".join(letters)


def head_to_head(matches, team_a, team_b):
    games = [m for m in matches
             if {m.home_team, m.away_team} == {team_a, team_b}]
    record = {"games": len(games), team_a: 0, team_b: 0, "draws": 0,
              "goals_" + team_a: 0, "goals_" + team_b: 0}
    for m in games:
        record["goals_" + m.home_team] += m.home_goals
        record["goals_" + m.away_team] += m.away_goals
        winner = m.result()
        if winner == "D":
            record["draws"] += 1
        elif winner == "H":
            record[m.home_team] += 1
        else:
            record[m.away_team] += 1
    return record


def top_attacks_defences(table, top_n=3):
    if not table:
        return [], []
    names = [t.name for t in table]
    gf = np.array([t.goals_for for t in table])
    ga = np.array([t.goals_against for t in table])
    att = np.argsort(-gf, kind="stable")[:top_n]
    dfn = np.argsort(ga, kind="stable")[:top_n]
    return ([(names[i], int(gf[i])) for i in att],
            [(names[i], int(ga[i])) for i in dfn])


def build_summary_dict(matches):
    stats = goal_statistics(matches)
    if stats is None:
        return {}
    stats = dict(stats)
    stats["highest_scoring_match"] = str(stats["highest_scoring_match"])
    table = build_league_table(matches)
    return {
        "goal_statistics": stats,
        "home_away": home_away_analysis(matches),
        "league_table": [t.to_tuple() for t in table],
    }
