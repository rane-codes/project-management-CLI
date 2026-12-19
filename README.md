# Project Management CLI Tool

A command-line tracker for **users**, **projects** and **tasks**, built in Python
with `argparse`, JSON file storage and the `rich` package for readable output.

## Features

- Create and list users (`Person` -> `User` inheritance)
- Add projects to users (one-to-many: User -> Projects) and search them
- Add tasks to projects (one-to-many: Project -> Tasks), assign them to users, edit them and mark them complete
- A project's contributors are derived from who its tasks are assigned to, so a user can contribute to projects they don't own
- All data is saved to `data/data.json` after every change
- Friendly errors for bad input and for missing or corrupt data files (a corrupt file is never overwritten)

## Project structure

```
main.py          CLI entry point (argparse subcommands)
models/          Person, User, Project, Task classes
utils/           validators, JSON storage, rich display helpers
data/data.json   saved data (sample data included)
tests/           pytest unit and CLI tests
Pipfile          dependencies (requirements.txt is provided too)
```

## Setup

Requires Python 3.9+.

**With pipenv**

```bash
pip install pipenv
pipenv install --dev
pipenv shell
```

**With pip**

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

## Usage

```bash
python main.py --help
python main.py <command> --help
```

| Command | Purpose | Example |
|---|---|---|
| `add-user` | Create a user | `python main.py add-user --name "Alex" --email alex@example.com` |
| `list-users` | List users | `python main.py list-users` |
| `add-project` | Add a project to a user | `python main.py add-project --user "Alex" --title "CLI Tool" --due-date 2026-12-31` |
| `list-projects` | List projects (optionally one user's) | `python main.py list-projects --user "Alex"` |
| `search-projects` | Search title/description | `python main.py search-projects --keyword cli` |
| `edit-project` | Change title, description or due date | `python main.py edit-project --title "CLI Tool" --due-date 2027-01-15` |
| `add-task` | Add a task to a project | `python main.py add-task --project "CLI Tool" --title "Implement add-task" --assign "Alex"` |
| `list-tasks` | List tasks (filter by project, user, status) | `python main.py list-tasks --project "CLI Tool" --status pending` |
| `edit-task` | Change title, status or assignee | `python main.py edit-task --id 1 --status in-progress` |
| `complete-task` | Mark a task complete | `python main.py complete-task --id 1` |

Notes:

- Names and project titles are matched case-insensitively. Project titles must be unique.
- Task statuses are `pending`, `in-progress` and `complete`.
- Due dates are stored as `YYYY-MM-DD`; other formats such as `15 Jan 2027` are converted automatically (day first).

## Running the tests

```bash
python -m pytest
```

## Known issues / limitations

- Users cannot be renamed or deleted, and there are no delete commands for projects or tasks yet.
- Tasks store their assignee by name, so renaming users (if added later) would need an update step.
- Data is stored in a single JSON file, so it is not safe for several people to edit at the same time.
