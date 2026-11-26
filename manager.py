import file_handler


class LeagueManager:

    def __init__(self, data_file):
        self.data_file = data_file
        self.matches = []
        self.match_ids = set()

    def load(self):
        self.matches, skipped = file_handler.load_matches(self.data_file)
        self.match_ids = {m.match_id for m in self.matches}
        return len(self.matches), skipped

    def save(self):
        return file_handler.save_matches(self.data_file, self.matches)

    def next_id(self):
        return max(self.match_ids, default=0) + 1

    def add_match(self, match):
        if match.match_id in self.match_ids:
            raise ValueError(f"Match ID {match.match_id} already exists.")
        self.matches.append(match)
        self.match_ids.add(match.match_id)

    def find_by_id(self, match_id):
        for m in self.matches:
            if m.match_id == match_id:
                return m
        return None

    def search(self, team=None, date=None):
        results = []

        for m in self.matches:
            if team is not None and not m.involves(team):
                continue

            if date is not None and m.date != date:
                continue

            results.append(m)

        return results

    def update_match(self, match_id, date=None, home_goals=None,
                     away_goals=None):
        match = self.find_by_id(match_id)

        if match is None:
            return False

        if date is not None:
            match.date = date

        if home_goals is not None:
            match.home_goals = home_goals

        if away_goals is not None:
            match.away_goals = away_goals

        return True

    def delete_match(self, match_id):
        match = self.find_by_id(match_id)

        if match is None:
            return False

        self.matches.remove(match)
        self.match_ids.discard(match_id)

        return True
