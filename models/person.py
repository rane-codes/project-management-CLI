"""Base class shared by anyone who can appear in the tracker."""
from utils.validators import clean_text, validate_email


class Person:
    """A named person with an optional email address (validated by setters)."""

    def __init__(self, name, email=""):
        """Create a person; invalid names or emails raise ValueError."""
        self.name = name
        self.email = email

    @property
    def name(self):
        """str: display name, never empty."""
        return self._name

    @name.setter
    def name(self, value):
        """Set the name, stripping whitespace and rejecting empty values."""
        self._name = clean_text(value, "Name")

    @property
    def email(self):
        """str: email address, or '' when none was given."""
        return self._email

    @email.setter
    def email(self, value):
        """Set the email after checking its format."""
        self._email = validate_email(value)

    def __str__(self):
        """Human-friendly text for CLI output."""
        return f"{self.name} <{self.email}>" if self.email else self.name

    def __repr__(self):
        """Developer-friendly text for debugging."""
        return f"Person(name={self.name!r}, email={self.email!r})"
