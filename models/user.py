"""A user who owns many projects."""
from .person import Person
from .project import Project


class User(Person):
    """A Person that can own projects (one-to-many: User -> Projects)."""

    _next_id = 1  # class attribute: ID counter shared by all users

    def __init__(self, name, email="", user_id=None):
        """Create a user; `user_id` is only passed when loading saved data."""
        super().__init__(name, email)
        self.projects = []
        self.id = user_id if user_id is not None else User._next_id
        User._next_id = max(User._next_id, self.id + 1)

    def add_project(self, project):
        """Attach a project to this user and record the owner on it."""
        project.owner = self.name
        self.projects.append(project)
        return project

    def find_project(self, title):
        """Return one of this user's projects by title, or None."""
        return Project.find_by_title(self.projects, title)

    @classmethod
    def find_by_name(cls, users, name):
        """Return the user whose name matches (case-insensitive), or None."""
        wanted = (name or "").strip().lower()
        return next((u for u in users if u.name.lower() == wanted), None)

    @classmethod
    def reset_counter(cls):
        """Restart ID numbering (used when reloading data and in tests)."""
        cls._next_id = 1

    def to_dict(self):
        """Convert to a JSON-friendly dict (projects are nested)."""
        return {
            "id": self.id,
            "name": self.name,
            "email": self.email,
            "projects": [project.to_dict() for project in self.projects],
        }

    @classmethod
    def from_dict(cls, data):
        """Rebuild a user (with projects and tasks) from `to_dict` output."""
        user = cls(data["name"], data.get("email", ""), user_id=data["id"])
        for project_data in data.get("projects", []):
            user.add_project(Project.from_dict(project_data))
        return user

    def __str__(self):
        """Human-friendly text for CLI output."""
        return f"#{self.id} {super().__str__()} ({len(self.projects)} projects)"

    def __repr__(self):
        """Developer-friendly text for debugging."""
        return f"User(id={self.id}, name={self.name!r}, email={self.email!r}, projects={len(self.projects)})"
