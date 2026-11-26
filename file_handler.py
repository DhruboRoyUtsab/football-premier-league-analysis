import json


def export_summary_json(path, summary):
    try:
        with open(path, "w", encoding="utf-8") as f:
            json.dump(summary, f, indent=4)
        return True
    except (OSError, TypeError) as err:
        print(f"  ! Could not export to '{path}': {err}")
        return False
