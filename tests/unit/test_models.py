"""
tests/unit/test_models.py

Unit tests: test individual functions in isolation, with no Flask app,
no HTTP layer, and no real request/response cycle. These are the fastest,
most granular tests in the suite.
"""

import pytest

from app.models import validate_task_data, generate_task_id, TaskStore


class TestValidateTaskData:
    def test_valid_task_passes(self):
        is_valid, error = validate_task_data({"title": "Buy milk"})
        assert is_valid is True
        assert error is None

    def test_missing_title_fails(self):
        is_valid, error = validate_task_data({})
        assert is_valid is False
        assert "title" in error

    def test_empty_title_fails(self):
        is_valid, error = validate_task_data({"title": "   "})
        assert is_valid is False

    def test_title_too_long_fails(self):
        is_valid, error = validate_task_data({"title": "x" * 201})
        assert is_valid is False
        assert "200 characters" in error

    def test_non_dict_input_fails(self):
        is_valid, error = validate_task_data("not a dict")
        assert is_valid is False

    def test_done_must_be_boolean(self):
        is_valid, error = validate_task_data({"title": "Buy milk", "done": "yes"})
        assert is_valid is False
        assert "boolean" in error

    def test_done_defaults_are_accepted(self):
        is_valid, _ = validate_task_data({"title": "Buy milk", "done": True})
        assert is_valid is True


class TestGenerateTaskId:
    def test_first_id_is_one(self):
        assert generate_task_id([]) == 1

    def test_increments_from_existing_max(self):
        assert generate_task_id([1, 2, 5]) == 6

    def test_handles_single_existing_id(self):
        assert generate_task_id([7]) == 8


class TestTaskStore:
    def test_create_and_get_task(self):
        store = TaskStore()
        task = store.create_task(title="Write tests")
        assert task["title"] == "Write tests"
        assert task["done"] is False
        assert store.get_task(task["id"]) == task

    def test_list_tasks_returns_all(self):
        store = TaskStore()
        store.create_task(title="One")
        store.create_task(title="Two")
        assert len(store.list_tasks()) == 2

    def test_update_task(self):
        store = TaskStore()
        task = store.create_task(title="Original")
        updated = store.update_task(task["id"], {"done": True})
        assert updated["done"] is True
        assert updated["title"] == "Original"

    def test_update_nonexistent_task_returns_none(self):
        store = TaskStore()
        assert store.update_task(999, {"done": True}) is None

    def test_delete_task(self):
        store = TaskStore()
        task = store.create_task(title="To delete")
        assert store.delete_task(task["id"]) is True
        assert store.get_task(task["id"]) is None

    def test_delete_nonexistent_task_returns_false(self):
        store = TaskStore()
        assert store.delete_task(999) is False
