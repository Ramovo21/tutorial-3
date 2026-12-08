import unittest
from datetime import datetime, timedelta
from unittest.mock import Mock

from clean_code import (
    filter_visible_enrollments,
    filter_visible_enrollments_round1,
    proc,
)
from task_service import Task, TaskService


class CleanCodeTests(unittest.TestCase):
    def test_both_passes_preserve_original_behavior(self):
        cutoff = datetime(2026, 1, 1)
        records = [
            (index, 10, status, cutoff + timedelta(days=offset))
            for index, (status, offset) in enumerate(
                (status, offset) for status in (0, 1, 2) for offset in (-1, 0, 1)
            )
        ]
        for data in ([], records, list(reversed(records)), records + records):
            original = data.copy()
            for include_future in (False, True):
                for function in (filter_visible_enrollments_round1, filter_visible_enrollments):
                    with self.subTest(function=function.__name__, flag=include_future, data=data):
                        self.assertEqual(function(data, include_future, cutoff), proc(data, include_future, cutoff))
                        self.assertEqual(data, original)

    def test_deadline_boundary_and_flag_do_not_include_inactive_records(self):
        cutoff = datetime(2026, 1, 1)
        at_cutoff = (1, 10, 1, cutoff)
        future = (2, 10, 1, cutoff + timedelta(days=1))
        inactive = (3, 10, 0, cutoff)
        self.assertEqual(filter_visible_enrollments([at_cutoff, future, inactive], False, cutoff), [at_cutoff])
        self.assertEqual(filter_visible_enrollments([at_cutoff, future, inactive], True, cutoff), [at_cutoff, future])


class TaskServiceTests(unittest.TestCase):
    def test_invalid_title_has_no_side_effects(self):
        repository, notifier = Mock(), Mock()
        service = TaskService(repository, notifier)
        for title in (None, ""):
            self.assertIsNone(service.create_task(title, False, "student"))
        repository.create.assert_not_called()
        notifier.task_created.assert_not_called()

    def test_create_and_notify_through_injected_interfaces(self):
        repository, notifier = Mock(), Mock()
        service = TaskService(repository, notifier)
        task = service.create_task("Read tutorial", False, "student")
        self.assertEqual(task, Task("Read tutorial", "student"))
        repository.create.assert_called_once_with(task)
        notifier.task_created.assert_called_once_with(task)
        repository.list_for_user.assert_not_called()

    def test_return_user_tasks_when_requested(self):
        repository, notifier = Mock(), Mock()
        expected = [Task("Read tutorial", "student")]
        repository.list_for_user.return_value = expected
        result = TaskService(repository, notifier).create_task("Read tutorial", True, "student")
        self.assertEqual(result, expected)
        repository.list_for_user.assert_called_once_with("student")


if __name__ == "__main__":
    unittest.main()
