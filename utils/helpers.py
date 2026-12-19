"""Small lookup helpers that work across the whole object graph."""


def all_projects(users):
    """Return every project owned by every user as one flat list."""
    return [project for user in users for project in user.projects]


def all_tasks(users):
    """Return (project, task) pairs for every task in the system."""
    return [(project, task) for project in all_projects(users) for task in project.tasks]


def find_task(users, task_id):
    """Return the (project, task) pair with the given id, or (None, None)."""
    for project, task in all_tasks(users):
        if task.id == task_id:
            return project, task
    return None, None
