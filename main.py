"""Command-line entry point for the Python Project Management CLI Tool."""
import argparse
import sys

from models import Project, Task, User, VALID_STATUSES
from utils import display
from utils.helpers import all_projects, all_tasks, find_task
from utils.storage import DEFAULT_PATH, StorageError, load_users, save_users


# ---------- lookups ----------
def require_user(users, name):
    """Return the named user or raise ValueError if they do not exist."""
    user = User.find_by_name(users, name)
    if user is None:
        raise ValueError(f"No user named '{name}'. Add them first with: add-user --name \"{name}\"")
    return user


def require_project(users, title):
    """Return the project with this title or raise ValueError."""
    project = Project.find_by_title(all_projects(users), title)
    if project is None:
        raise ValueError(f"No project titled '{title}'.")
    return project


# ---------- command handlers (each returns True when data changed) ----------
def cmd_add_user(args, users):
    """add-user: create a new user."""
    if User.find_by_name(users, args.name):
        raise ValueError(f"User '{args.name}' already exists.")
    user = User(args.name, args.email or "")
    users.append(user)
    display.show_message(f"Added user {user.name} (id {user.id}).")
    return True


def cmd_list_users(args, users):
    """list-users: show every user."""
    display.print_users(users)
    return False


def cmd_add_project(args, users):
    """add-project: create a project owned by an existing user."""
    user = require_user(users, args.user)
    if Project.find_by_title(all_projects(users), args.title):
        raise ValueError(f"A project titled '{args.title}' already exists.")
    project = Project(args.title, args.description or "", args.due_date)
    user.add_project(project)
    display.show_message(f"Added project '{project.title}' to {user.name} (id {project.id}).")
    return True


def cmd_list_projects(args, users):
    """list-projects: show all projects, or only one user's."""
    if args.user:
        user = require_user(users, args.user)
        display.print_projects(user.projects, title=f"Projects owned by {user.name}")
    else:
        display.print_projects(all_projects(users))
    return False


def cmd_search_projects(args, users):
    """search-projects: find projects by keyword in title or description."""
    pool = require_user(users, args.user).projects if args.user else all_projects(users)
    keyword = args.keyword.strip().lower()
    matches = [p for p in pool if keyword in p.title.lower() or keyword in p.description.lower()]
    display.print_projects(matches, title=f"Projects matching '{args.keyword}'")
    return False


def cmd_edit_project(args, users):
    """edit-project: change a project's title, description or due date."""
    project = require_project(users, args.title)
    if args.new_title is None and args.description is None and args.due_date is None:
        raise ValueError("Nothing to update. Use --new-title, --description or --due-date.")
    if args.new_title is not None:
        clash = Project.find_by_title(all_projects(users), args.new_title)
        if clash and clash is not project:
            raise ValueError(f"A project titled '{args.new_title}' already exists.")
        project.title = args.new_title
    if args.description is not None:
        project.description = args.description
    if args.due_date is not None:
        project.due_date = args.due_date
    display.show_message(f"Updated project '{project.title}'.")
    return True


def cmd_add_task(args, users):
    """add-task: add a task to a project, optionally assigned to a user."""
    project = require_project(users, args.project)
    assignee = require_user(users, args.assign).name if args.assign else None
    task = project.add_task(Task(args.title, assigned_to=assignee))
    display.show_message(f"Added task #{task.id} '{task.title}' to '{project.title}'.")
    return True


def cmd_list_tasks(args, users):
    """list-tasks: show tasks, filtered by project, user or status."""
    rows = all_tasks(users)
    if args.project:
        project = require_project(users, args.project)
        rows = [(p, t) for p, t in rows if p is project]
    if args.user:
        name = require_user(users, args.user).name
        rows = [(p, t) for p, t in rows if t.assigned_to == name]
    if args.status:
        rows = [(p, t) for p, t in rows if t.status == args.status]
    display.print_tasks(rows)
    return False


def cmd_edit_task(args, users):
    """edit-task: change a task's title, status or assignee."""
    project, task = find_task(users, args.id)
    if task is None:
        raise ValueError(f"No task with id {args.id}.")
    if args.title is None and args.status is None and args.assign is None:
        raise ValueError("Nothing to update. Use --title, --status or --assign.")
    if args.title is not None:
        task.title = args.title
    if args.status is not None:
        task.status = args.status
    if args.assign is not None:
        task.assigned_to = require_user(users, args.assign).name
    display.show_message(f"Updated task #{task.id} in '{project.title}'.")
    return True


def cmd_complete_task(args, users):
    """complete-task: mark a task as complete."""
    project, task = find_task(users, args.id)
    if task is None:
        raise ValueError(f"No task with id {args.id}.")
    if task.is_complete:
        display.show_message(f"Task #{task.id} was already complete.")
        return False
    task.complete()
    display.show_message(f"Completed task #{task.id} '{task.title}' in '{project.title}'.")
    return True


# @@HANDLERS@@


# ---------- parser ----------
def build_parser():
    """Create the argparse parser with all subcommands."""
    parser = argparse.ArgumentParser(
        prog="main.py",
        description="Manage users, projects and tasks from the command line.",
        epilog='Example: python main.py add-user --name "Alex"',
    )
    sub = parser.add_subparsers(dest="command", metavar="<command>")

    def add(name, func, help_text):
        """Register a subcommand and attach its handler."""
        command = sub.add_parser(name, help=help_text, description=help_text)
        command.set_defaults(func=func)
        return command

    p = add("add-user", cmd_add_user, "Create a user")
    p.add_argument("--name", required=True, help="user's name")
    p.add_argument("--email", help="user's email address")

    add("list-users", cmd_list_users, "List all users")

    p = add("add-project", cmd_add_project, "Add a project to a user")
    p.add_argument("--user", required=True, help="name of the owning user")
    p.add_argument("--title", required=True, help="project title (must be unique)")
    p.add_argument("--description", help="short description")
    p.add_argument("--due-date", help="due date, e.g. 2026-12-31")

    p = add("list-projects", cmd_list_projects, "List projects (optionally for one user)")
    p.add_argument("--user", help="only show this user's projects")

    p = add("search-projects", cmd_search_projects, "Search projects by keyword")
    p.add_argument("--keyword", required=True, help="text to look for in title or description")
    p.add_argument("--user", help="only search this user's projects")

    p = add("edit-project", cmd_edit_project, "Edit a project")
    p.add_argument("--title", required=True, help="current project title")
    p.add_argument("--new-title", help="new title")
    p.add_argument("--description", help="new description")
    p.add_argument("--due-date", help="new due date")

    p = add("add-task", cmd_add_task, "Add a task to a project")
    p.add_argument("--project", required=True, help="project title")
    p.add_argument("--title", required=True, help="task title")
    p.add_argument("--assign", help="name of the user to assign")

    p = add("list-tasks", cmd_list_tasks, "List tasks (filter by project, user or status)")
    p.add_argument("--project", help="only tasks in this project")
    p.add_argument("--user", help="only tasks assigned to this user")
    p.add_argument("--status", choices=VALID_STATUSES, help="only tasks with this status")

    p = add("edit-task", cmd_edit_task, "Edit a task")
    p.add_argument("--id", type=int, required=True, help="task id (see list-tasks)")
    p.add_argument("--title", help="new title")
    p.add_argument("--status", choices=VALID_STATUSES, help="new status")
    p.add_argument("--assign", help="assign to this user")

    p = add("complete-task", cmd_complete_task, "Mark a task as complete")
    p.add_argument("--id", type=int, required=True, help="task id (see list-tasks)")

    # @@PARSER@@
    return parser


def run(argv=None, data_path=DEFAULT_PATH):
    """Parse `argv`, run the chosen command and return a process exit code."""
    parser = build_parser()
    args = parser.parse_args(argv)
    if not getattr(args, "func", None):
        parser.print_help()
        return 0
    try:
        users = load_users(data_path)
        if args.func(args, users):
            save_users(users, data_path)
    except (ValueError, StorageError) as err:
        display.show_error(str(err))
        return 1
    return 0


def main():
    """Console entry point."""
    sys.exit(run())


if __name__ == "__main__":
    main()
