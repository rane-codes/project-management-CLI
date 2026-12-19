"""End-to-end tests that drive the CLI through main.run()."""
from main import run
from utils.storage import load_users


def cli(path, *argv):
    """Run the CLI against a temporary data file."""
    return run(list(argv), data_path=path)


def test_full_workflow_persists(tmp_path):
    path = tmp_path / "data.json"
    assert cli(path, "add-user", "--name", "Alex", "--email", "alex@example.com") == 0
    assert cli(path, "add-user", "--name", "Wanjiru") == 0
    assert cli(path, "add-project", "--user", "Alex", "--title", "CLI Tool", "--due-date", "2026-12-31") == 0
    assert cli(path, "add-task", "--project", "CLI Tool", "--title", "Implement add-task", "--assign", "Wanjiru") == 0
    assert cli(path, "complete-task", "--id", "1") == 0

    users = load_users(path)
    project = users[0].projects[0]
    assert project.tasks[0].status == "complete"
    assert project.contributors == ["Wanjiru"]


def test_duplicate_user_fails(tmp_path, capsys):
    path = tmp_path / "data.json"
    cli(path, "add-user", "--name", "Alex")
    assert cli(path, "add-user", "--name", "alex") == 1
    assert "already exists" in capsys.readouterr().out


def test_unknown_user_and_project_fail(tmp_path):
    path = tmp_path / "data.json"
    assert cli(path, "add-project", "--user", "Ghost", "--title", "X") == 1
    cli(path, "add-user", "--name", "Alex")
    assert cli(path, "add-task", "--project", "Missing", "--title", "T") == 1
    assert cli(path, "complete-task", "--id", "99") == 1


def test_invalid_input_is_rejected(tmp_path):
    path = tmp_path / "data.json"
    assert cli(path, "add-user", "--name", "Alex", "--email", "bad") == 1
    cli(path, "add-user", "--name", "Alex")
    assert cli(path, "add-project", "--user", "Alex", "--title", "P", "--due-date", "soon") == 1


def test_list_and_search(tmp_path, capsys):
    path = tmp_path / "data.json"
    cli(path, "add-user", "--name", "Alex")
    cli(path, "add-project", "--user", "Alex", "--title", "Website", "--description", "Landing page")
    cli(path, "add-project", "--user", "Alex", "--title", "Mobile App")
    capsys.readouterr()

    assert cli(path, "search-projects", "--keyword", "landing") == 0
    out = capsys.readouterr().out
    assert "Website" in out and "Mobile App" not in out

    assert cli(path, "list-projects", "--user", "Alex") == 0
    out = capsys.readouterr().out
    assert "Website" in out and "Mobile App" in out


def test_edit_project_and_task(tmp_path):
    path = tmp_path / "data.json"
    cli(path, "add-user", "--name", "Alex")
    cli(path, "add-project", "--user", "Alex", "--title", "Old")
    cli(path, "add-task", "--project", "Old", "--title", "T")
    assert cli(path, "edit-project", "--title", "Old", "--new-title", "New", "--due-date", "2027-01-15") == 0
    assert cli(path, "edit-task", "--id", "1", "--status", "in-progress", "--assign", "Alex") == 0
    assert cli(path, "edit-project", "--title", "New") == 1  # nothing to update

    project = load_users(path)[0].projects[0]
    assert (project.title, project.due_date) == ("New", "2027-01-15")
    assert (project.tasks[0].status, project.tasks[0].assigned_to) == ("in-progress", "Alex")


def test_corrupt_file_is_not_overwritten(tmp_path):
    path = tmp_path / "data.json"
    path.write_text("{ broken")
    assert cli(path, "add-user", "--name", "Alex") == 1
    assert path.read_text() == "{ broken"


def test_no_command_prints_help(tmp_path, capsys):
    assert run([], data_path=tmp_path / "data.json") == 0
    assert "add-user" in capsys.readouterr().out
