"""Tests for JSON persistence."""
import json

import pytest

from models import Project, Task, User
from utils.storage import StorageError, load_users, save_users


def sample_users():
    user = User("Alex", "alex@example.com")
    project = user.add_project(Project("CLI", "demo", "2026-12-31"))
    project.add_task(Task("one", assigned_to="Alex"))
    return [user]


def test_save_and_load_round_trip(tmp_path):
    path = tmp_path / "nested" / "data.json"
    users = sample_users()
    save_users(users, path)
    loaded = load_users(path)
    assert [u.to_dict() for u in loaded] == [u.to_dict() for u in users]


def test_missing_file_returns_empty_list(tmp_path):
    assert load_users(tmp_path / "nope.json") == []


def test_malformed_json_raises_storage_error(tmp_path):
    path = tmp_path / "data.json"
    path.write_text("{ not json")
    with pytest.raises(StorageError):
        load_users(path)


def test_unexpected_structure_raises_storage_error(tmp_path):
    path = tmp_path / "data.json"
    path.write_text(json.dumps({"users": [{"name": "No id"}]}))
    with pytest.raises(StorageError):
        load_users(path)


def test_counters_continue_after_load(tmp_path):
    path = tmp_path / "data.json"
    save_users(sample_users(), path)
    load_users(path)
    assert User("New").id == 2
    assert Project("New").id == 2
    assert Task("New").id == 2
