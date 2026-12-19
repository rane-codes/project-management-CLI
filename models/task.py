"""A single unit of work that belongs to one project."""
from utils.validators import clean_text

VALID_STATUSES = ("pending", "in-progress", "complete")


class Task:
    """A task with a title, a status and an optional assignee (user name)."""

    _next_id = 1  # class attribute: ID counter shared by all tasks

    def __init__(self, title, status="pending", assigned_to=None, task_id=None):
        """Create a task; `task_id` is only passed when loading saved data."""
        self.title = title
        self.status = status
        self.assigned_to = assigned_to
        self.id = task_id if task_id is not None else Task._next_id
        Task._next_id = max(Task._next_id, self.id + 1)

    @property
    def title(self):
        """str: short description of the work."""
        return self._title

    @title.setter
    def title(self, value):
        """Set the title; empty titles are rejected."""
        self._title = clean_text(value, "Task title")

    @property
    def status(self):
        """str: one of VALID_STATUSES."""
        return self._status

    @status.setter
    def status(self, value):
        """Set the status; anything outside VALID_STATUSES is rejected."""
        value = str(value).strip().lower()
        if value not in VALID_STATUSES:
            raise ValueError(f"Status must be one of: {', '.join(VALID_STATUSES)}.")
        self._status = value

    @property
    def assigned_to(self):
        """str | None: name of the user working on this task."""
        return self._assigned_to

    @assigned_to.setter
    def assigned_to(self, value):
        """Set the assignee; empty values mean 'unassigned'."""
        value = (value or "").strip()
        self._assigned_to = value or None

    @property
    def is_complete(self):
        """bool: True once the task is finished."""
        return self._status == "complete"

    def complete(self):
        """Mark the task as complete."""
        self._status = "complete"

    @classmethod
    def find_by_id(cls, tasks, task_id):
        """Return the task with this id from `tasks`, or None."""
        return next((task for task in tasks if task.id == task_id), None)

    @classmethod
    def reset_counter(cls):
        """Restart ID numbering (used when reloading data and in tests)."""
        cls._next_id = 1

    def to_dict(self):
        """Convert to a JSON-friendly dict."""
        return {"id": self.id, "title": self.title, "status": self.status, "assigned_to": self.assigned_to}

    @classmethod
    def from_dict(cls, data):
        """Rebuild a task from a dict created by `to_dict`."""
        return cls(data["title"], data.get("status", "pending"), data.get("assigned_to"), task_id=data["id"])

    def __str__(self):
        """Human-friendly text for CLI output."""
        mark = "x" if self.is_complete else " "
        return f"[{mark}] #{self.id} {self.title} ({self.status})"

    def __repr__(self):
        """Developer-friendly text for debugging."""
        return f"Task(id={self.id}, title={self.title!r}, status={self.status!r}, assigned_to={self.assigned_to!r})"
