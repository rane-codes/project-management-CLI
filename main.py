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
