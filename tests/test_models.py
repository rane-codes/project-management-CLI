"""Unit tests for the domain classes."""
import pytest

from models import Person, Project, Task, User


def test_task_defaults_and_ids():
    first, second = Task("Write code"), Task("Write tests")
    assert first.status == "pending" and first.assigned_to is None
    assert (first.id, second.id) == (1, 2)


def test_task_rejects_empty_title_and_bad_status():
    with pytest.raises(ValueError):
        Task("   ")
    with pytest.raises(ValueError):
        Task("Ok", status="almost-done")


def test_task_complete():
    task = Task("Ship it")
    task.complete()
    assert task.is_complete and task.status == "complete"


def test_user_is_a_person_and_validates_email():
    user = User("Alex", "alex@example.com")
    assert isinstance(user, Person)
    with pytest.raises(ValueError):
        User("Alex", "not-an-email")
    with pytest.raises(ValueError):
        User("")


def test_project_dates_are_normalised():
    assert Project("A", due_date="2026-12-31").due_date == "2026-12-31"
    assert Project("B", due_date="31/12/2026").due_date == "2026-12-31"
    assert Project("C").due_date is None
    with pytest.raises(ValueError):
        Project("D", due_date="someday")


def test_project_progress_and_contributors():
    project = Project("CLI")
    project.add_task(Task("one", assigned_to="Alex"))
    done = project.add_task(Task("two", assigned_to="Wanjiru"))
    done.complete()
    assert project.progress == (1, 2)
    assert project.contributors == ["Alex", "Wanjiru"]


def test_user_add_project_sets_owner_and_find():
    user = User("Alex")
    project = user.add_project(Project("CLI Tool"))
    assert project.owner == "Alex"
    assert user.find_project("cli tool") is project
    assert user.find_project("missing") is None


def test_find_by_name_is_case_insensitive():
    users = [User("Alex"), User("Wanjiru")]
    assert User.find_by_name(users, "  wanjiru ").name == "Wanjiru"
    assert User.find_by_name(users, "Zed") is None


def test_round_trip_through_dict():
    user = User("Alex", "alex@example.com")
    project = user.add_project(Project("CLI", "desc", "2026-12-31"))
    project.add_task(Task("one", assigned_to="Alex"))
    clone = User.from_dict(user.to_dict())
    assert clone.to_dict() == user.to_dict()
    assert clone.projects[0].owner == "Alex"


def test_string_representations():
    user = User("Alex")
    assert "Alex" in str(user) and "User(" in repr(user)
    assert "pending" in str(Task("x")) and "Task(" in repr(Task("x"))
    assert "Project(" in repr(Project("p"))
