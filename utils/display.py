"""Pretty terminal output built on the `rich` package."""
from rich.console import Console
from rich.markup import escape
from rich.table import Table

console = Console()

STATUS_COLOURS = {"pending": "yellow", "in-progress": "cyan", "complete": "green"}


def show_message(text):
    """Print a green success message."""
    console.print(f"[green]✔[/green] {escape(text)}")


def show_error(text):
    """Print a red error message."""
    console.print(f"[bold red]Error:[/bold red] {escape(text)}")


def _empty(label):
    """Print a friendly 'nothing here' line."""
    console.print(f"[yellow]No {label} found.[/yellow]")


def print_users(users):
    """Render users as a table."""
    if not users:
        return _empty("users")
    table = Table(title="Users")
    table.add_column("ID", justify="right")
    table.add_column("Name")
    table.add_column("Email")
    table.add_column("Projects", justify="right")
    for user in users:
        table.add_row(str(user.id), escape(user.name), escape(user.email or "-"), str(len(user.projects)))
    console.print(table)


def print_projects(projects, title="Projects"):
    """Render projects as a table."""
    if not projects:
        return _empty("projects")
    table = Table(title=title)
    table.add_column("ID", justify="right")
    table.add_column("Title")
    table.add_column("Owner")
    table.add_column("Due")
    table.add_column("Done", justify="right")
    table.add_column("Contributors")
    table.add_column("Description")
    for project in projects:
        done, total = project.progress
        table.add_row(
            str(project.id),
            escape(project.title),
            escape(project.owner or "-"),
            project.due_date or "-",
            f"{done}/{total}",
            escape(", ".join(project.contributors) or "-"),
            escape(project.description or "-"),
        )
    console.print(table)


def print_tasks(rows, title="Tasks"):
    """Render (project, task) pairs as a table."""
    if not rows:
        return _empty("tasks")
    table = Table(title=title)
    table.add_column("ID", justify="right")
    table.add_column("Title")
    table.add_column("Project")
    table.add_column("Status")
    table.add_column("Assigned to")
    for project, task in rows:
        colour = STATUS_COLOURS.get(task.status, "white")
        table.add_row(
            str(task.id),
            escape(task.title),
            escape(project.title),
            f"[{colour}]{task.status}[/{colour}]",
            escape(task.assigned_to or "-"),
        )
    console.print(table)
