"""
app/models.py

Core task data logic, kept separate from the Flask routes so it can be
unit tested in isolation, without needing an HTTP server or test client.
"""


def validate_task_data(data):
    """
    Validate incoming task data. Returns (is_valid, error_message).
    error_message is None when is_valid is True.
    """
    if not isinstance(data, dict):
        return False, "Task data must be a JSON object"

    title = data.get("title")
    if not title or not isinstance(title, str) or not title.strip():
        return False, "Task title is required and must be a non-empty string"

    if len(title) > 200:
        return False, "Task title must be 200 characters or fewer"

    done = data.get("done", False)
    if not isinstance(done, bool):
        return False, "Task done must be a boolean"

    return True, None


def generate_task_id(existing_ids):
    """
    Generate the next integer ID given a collection of existing IDs.
    Starts at 1 for an empty collection.
    """
    if not existing_ids:
        return 1
    return max(existing_ids) + 1


class TaskStore:
    """
    A minimal in-memory task store. Used by the Flask app; kept separate
    so integration tests can exercise real create/read/update/delete logic
    through the API without needing a real database.
    """

    def __init__(self):
        self._tasks = {}

    def list_tasks(self):
        return list(self._tasks.values())

    def get_task(self, task_id):
        return self._tasks.get(task_id)

    def create_task(self, title, done=False):
        task_id = generate_task_id(self._tasks.keys())
        task = {"id": task_id, "title": title, "done": done}
        self._tasks[task_id] = task
        return task

    def update_task(self, task_id, updates):
        task = self._tasks.get(task_id)
        if task is None:
            return None
        task.update(updates)
        return task

    def delete_task(self, task_id):
        return self._tasks.pop(task_id, None) is not None

    def clear(self):
        self._tasks.clear()
