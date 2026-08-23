"""
app/app.py

A small Task API used as the sample application for this CI/CD testing
demo. Routes are intentionally thin -- validation and storage logic live
in models.py so they can be unit tested independently of Flask.
"""

from flask import Flask, jsonify, request

from app.models import TaskStore, validate_task_data


def create_app():
    app = Flask(__name__)
    store = TaskStore()

    @app.get("/health")
    def health():
        return jsonify({"status": "ok"}), 200

    @app.get("/tasks")
    def list_tasks():
        return jsonify(store.list_tasks()), 200

    @app.post("/tasks")
    def create_task():
        data = request.get_json(silent=True) or {}
        is_valid, error = validate_task_data(data)
        if not is_valid:
            return jsonify({"error": error}), 400

        task = store.create_task(title=data["title"], done=data.get("done", False))
        return jsonify(task), 201

    @app.get("/tasks/<int:task_id>")
    def get_task(task_id):
        task = store.get_task(task_id)
        if task is None:
            return jsonify({"error": "Task not found"}), 404
        return jsonify(task), 200

    @app.patch("/tasks/<int:task_id>")
    def update_task(task_id):
        data = request.get_json(silent=True) or {}
        task = store.update_task(task_id, data)
        if task is None:
            return jsonify({"error": "Task not found"}), 404
        return jsonify(task), 200

    @app.delete("/tasks/<int:task_id>")
    def delete_task(task_id):
        deleted = store.delete_task(task_id)
        if not deleted:
            return jsonify({"error": "Task not found"}), 404
        return "", 204

    return app


if __name__ == "__main__":
    create_app().run(host="0.0.0.0", port=5000)
