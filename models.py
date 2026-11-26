CLUBS = (
    "Arsenal", "Aston Villa", "Brighton", "Burnley", "Chelsea",
    "Crystal Palace", "Everton", "Fulham", "Leeds United", "Leicester City",
    "Liverpool", "Manchester City", "Manchester United", "Newcastle United",
    "Sheffield United", "Southampton", "Tottenham Hotspur",
    "West Bromwich Albion", "West Ham United", "Wolverhampton Wanderers",
)
MAX_GOALS = 20         
DATE_FORMAT = "%Y-%m-%d"


class Match:
    """A single Premier League match result."""

    def __init__(self, match_id, date, home_team, away_team,
                 home_goals, away_goals):
        self.match_id = match_id
        self.date = date
        self.home_team = home_team
        self.away_team = away_team
        self.home_goals = home_goals
        self.away_goals = away_goals

    def total_goals(self):
        return self.home_goals + self.away_goals

    def result(self):
        if self.home_goals > self.away_goals:
            return "H"
        elif self.home_goals < self.away_goals:
            return "A"
        return "D"

    def involves(self, team):
        return team in (self.home_team, self.away_team)

    def __str__(self):
        return (f"#{self.match_id:<3} {self.date}  "
                f"{self.home_team:<24} {self.home_goals} - {self.away_goals}"
                f"  {self.away_team}")


class TeamStats:
    def __init__(self, name):
        self.name = name
        self.played = 0
        self.wins = 0
        self.draws = 0
        self.losses = 0
        self.goals_for = 0
        self.goals_against = 0

    def add_result(self, scored, conceded):
        self.played += 1
        self.goals_for += scored
        self.goals_against += conceded
        if scored > conceded:
            self.wins += 1
        elif scored == conceded:
            self.draws += 1
        else:
            self.losses += 1

    @property
    def points(self):
        return self.wins * 3 + self.draws

    @property
    def goal_difference(self):
        return self.goals_for - self.goals_against

    def to_tuple(self):
        """Immutable table row: (name, P, W, D, L, GF, GA, GD, Pts)."""
        return (self.name, self.played, self.wins, self.draws, self.losses,
                self.goals_for, self.goals_against, self.goal_difference,
                self.points)
