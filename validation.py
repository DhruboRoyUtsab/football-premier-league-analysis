from datetime import datetime

from models import DATE_FORMAT


def read_int(prompt, minimum=None, maximum=None, allow_blank=False):
    while True:
        text = input(prompt).strip()
        if allow_blank and text == "":
            return None
        try:
            value = int(text)
        except ValueError:                      
            print("  ! Please enter a whole number.")
            continue
        if minimum is not None and value < minimum:
            print(f"  ! Value must be at least {minimum}.")
            continue
        if maximum is not None and value > maximum:
            print(f"  ! Value must be at most {maximum}.")
            continue
        return value


def read_date(prompt, allow_blank=False):
    while True:
        text = input(prompt).strip()
        if allow_blank and text == "":
            return None
        try:
            datetime.strptime(text, DATE_FORMAT)
        except ValueError:
            print("  ! Invalid date. Use YYYY-MM-DD (e.g. 2026-09-14).")
            continue
        return text


def read_team(prompt, valid_clubs, allow_blank=False, exclude=None):
    
    lookup = {}
    for club in valid_clubs:
        lookup[club.lower()] = club
        
    while True:
        text = input(prompt).strip()
        if allow_blank and text == "":
            return None
        if text == "":
            print("  ! This field cannot be empty.")
            continue
        club = lookup.get(text.lower())
        if club is None:
            print("  ! Unknown club. Type 'clubs' to list valid names.")
            if text.lower() == "clubs":
                print("    " + ", ".join(sorted(lookup.values())))
            continue
        if exclude is not None and club == exclude:
            print("  ! A club cannot play against itself.")
            continue
        return club


def read_nonempty(prompt):
    while True:
        text = input(prompt).strip()
        if text:
            return text
        print("  ! This field cannot be empty.")
