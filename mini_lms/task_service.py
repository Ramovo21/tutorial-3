"""Tutorial 3, Part 1: refactor of the supplied TaskService exercise."""

from dataclasses import dataclass
from typing import Protocol


@dataclass(frozen=True)
class Task:
    title: str
    user_id: str


class TaskRepository(Protocol):
    def create(self, task: Task) -> None: ...
    def list_for_user(self, user_id: str) -> list[Task]: ...


class TaskNotifier(Protocol):
    def task_created(self, task: Task) -> None: ...


class TaskService:
    def __init__(self, repository: TaskRepository, notifier: TaskNotifier):
        self.repository = repository
        self.notifier = notifier

    def create_task(
        self, title: str | None, include_user_tasks: bool, user_id: str
    ) -> Task | list[Task] | None:
        if title is None or title == "":
            return None
        task = Task(title=title, user_id=user_id)
        self.repository.create(task)
        self.notifier.task_created(task)
        if include_user_tasks:
            return self.repository.list_for_user(user_id)
        return task
