"""A project owned by one user and containing many tasks."""
from utils.validators import clean_text, validate_date

from .task import Task


class Project:
    """A project with a title, description, due date and a list of tasks."""

    _next_id = 1  # class attribute: ID counter shared by all projects

    def __init__(self, title, description="", due_date=None, project_id=None):
        """Create a project; `project_id` is only passed when loading saved data."""
        self.title = title
        self.description = description
        self.due_date = due_date
        self.owner = None  # owner's name, filled in by User.add_project
        self.tasks = []
        self.id = project_id if project_id is not None else Project._next_id
        Project._next_id = max(Project._next_id, self.id + 1)

    @property
    def title(self):
        """str: project name, never empty."""
        return self._title

    @title.setter
    def title(self, value):
        """Set the title; empty titles are rejected."""
        self._title = clean_text(value, "Project title")

    @property
    def description(self):
        """str: free-text description (may be empty)."""
        return self._description

    @description.setter
    def description(self, value):
        """Set the description, stripping whitespace."""
        self._description = (value or "").strip()

    @property
    def due_date(self):
        """str | None: due date as YYYY-MM-DD."""
        return self._due_date

    @due_date.setter
    def due_date(self, value):
        """Set the due date; invalid dates raise ValueError."""
        self._due_date = validate_date(value)

    @property
    def progress(self):
        """tuple[int, int]: (completed tasks, total tasks)."""
        return sum(task.is_complete for task in self.tasks), len(self.tasks)

    @property
    def contributors(self):
        """list[str]: sorted names of everyone assigned to a task here."""
        return sorted({task.assigned_to for task in self.tasks if task.assigned_to})

    def add_task(self, task):
        """Attach a task to this project and return it."""
        self.tasks.append(task)
        return task

    def find_task(self, task_id):
        """Return this project's task with the given id, or None."""
        return Task.find_by_id(self.tasks, task_id)

    @classmethod
    def find_by_title(cls, projects, title):
        """Return the project whose title matches (case-insensitive), or None."""
        wanted = (title or "").strip().lower()
        return next((p for p in projects if p.title.lower() == wanted), None)

    @classmethod
    def reset_counter(cls):
        """Restart ID numbering (used when reloading data and in tests)."""
        cls._next_id = 1

    def to_dict(self):
        """Convert to a JSON-friendly dict (tasks are nested)."""
        return {
            "id": self.id,
            "title": self.title,
            "description": self.description,
            "due_date": self.due_date,
            "tasks": [task.to_dict() for task in self.tasks],
        }

    @classmethod
    def from_dict(cls, data):
        """Rebuild a project (and its tasks) from `to_dict` output."""
        project = cls(data["title"], data.get("description", ""), data.get("due_date"), project_id=data["id"])
        for task_data in data.get("tasks", []):
            project.add_task(Task.from_dict(task_data))
        return project

    def __str__(self):
        """Human-friendly text for CLI output."""
        done, total = self.progress
        return f"#{self.id} {self.title} (owner: {self.owner or '-'}, due: {self.due_date or 'n/a'}, {done}/{total} done)"

    def __repr__(self):
        """Developer-friendly text for debugging."""
        return f"Project(id={self.id}, title={self.title!r}, due_date={self.due_date!r}, tasks={len(self.tasks)})"
