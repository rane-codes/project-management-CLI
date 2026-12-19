"""JSON persistence: save and load the whole user -> project -> task tree."""
import json
from pathlib import Path

from models import Project, Task, User

DEFAULT_PATH = Path(__file__).resolve().parent.parent / "data" / "data.json"


class StorageError(Exception):
    """Raised when the data file cannot be read or written safely."""


def save_users(users, path=DEFAULT_PATH):
    """Write all users (with nested projects and tasks) to a JSON file."""
    path = Path(path)
    payload = {"users": [user.to_dict() for user in users]}
    try:
        path.parent.mkdir(parents=True, exist_ok=True)
        with open(path, "w", encoding="utf-8") as handle:
            json.dump(payload, handle, indent=2)
    except OSError as err:
        raise StorageError(f"Could not write {path}: {err}") from err


def load_users(path=DEFAULT_PATH):
    """Read users from a JSON file.

    A missing file simply means 'no data yet' and returns an empty list.
    Unreadable or malformed files raise StorageError so we never overwrite
    data we could not understand.
    """
    # ID counters are class attributes; rebuild them from the loaded data.
    User.reset_counter()
    Project.reset_counter()
    Task.reset_counter()

    path = Path(path)
    if not path.exists():
        return []
    try:
        with open(path, "r", encoding="utf-8") as handle:
            raw = json.load(handle)
        return [User.from_dict(item) for item in raw["users"]]
    except json.JSONDecodeError as err:
        raise StorageError(f"{path} is not valid JSON ({err}). Fix or delete it.") from err
    except (KeyError, TypeError, ValueError, AttributeError) as err:
        raise StorageError(f"{path} has unexpected content ({err!r}). Fix or delete it.") from err
    except OSError as err:
        raise StorageError(f"Could not read {path}: {err}") from err
