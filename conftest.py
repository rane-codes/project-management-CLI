"""pytest configuration: keep ID counters isolated between tests."""
import pytest

from models import Project, Task, User


@pytest.fixture(autouse=True)
def reset_counters():
    """Reset the class-level ID counters before every test."""
    User.reset_counter()
    Project.reset_counter()
    Task.reset_counter()
    yield
