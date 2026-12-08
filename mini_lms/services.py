"""Local demo: dependency injection, payment Strategy and Repository."""
from __future__ import annotations

import sqlite3
from contextlib import closing
from typing import Protocol

COURSE_PRICE = 100_000


class Payment(Protocol):
    def pay(self, amount: int) -> bool: ...


class Repository(Protocol):
    def save(self, name: str, course: str) -> None: ...


class Notifier(Protocol):
    def send(self, recipient: str, message: str) -> str: ...


class ApprovedPayment:
    """Simulate a gateway approving the charge."""
    def pay(self, amount: int) -> bool:
        return True


class DeclinedPayment:
    """Simulate a gateway declining the charge."""
    def pay(self, amount: int) -> bool:
        return False


class MockPayment:
    """Configurable test double retained for the original demo API."""
    def __init__(self, success: bool):
        self.success = success

    def pay(self, amount: int) -> bool:
        return self.success


class SQLiteRepository:
    def __init__(self, path: str):
        self.path = path
        with closing(sqlite3.connect(path)) as db, db:
            db.execute(
                "CREATE TABLE IF NOT EXISTS enrollment "
                "(name TEXT, course TEXT, progress_percent REAL NOT NULL DEFAULT 0)"
            )
            columns = {row[1] for row in db.execute("PRAGMA table_info(enrollment)")}
            if "progress_percent" not in columns:
                # Preserve registrations made with the original two-column demo.
                db.execute(
                    "ALTER TABLE enrollment ADD COLUMN "
                    "progress_percent REAL NOT NULL DEFAULT 0"
                )

    def save(self, name: str, course: str) -> None:
        with closing(sqlite3.connect(self.path)) as db, db:
            db.execute(
                "INSERT INTO enrollment (name, course, progress_percent) VALUES (?, ?, 0)",
                (name, course),
            )

    def list(self) -> list[tuple[str, str]]:
        with closing(sqlite3.connect(self.path)) as db:
            return db.execute("SELECT name, course FROM enrollment ORDER BY rowid").fetchall()

    def list_with_progress(self) -> list[tuple[str, str, float]]:
        with closing(sqlite3.connect(self.path)) as db:
            return db.execute(
                "SELECT name, course, progress_percent FROM enrollment ORDER BY rowid"
            ).fetchall()


class Notification:
    """Record simulated notifications; no email is sent."""
    def __init__(self):
        self.messages: list[tuple[str, str]] = []

    def send(self, recipient: str, message: str) -> str:
        self.messages.append((recipient, message))
        return f"Thông báo giả lập tới {recipient}: {message}"


def enroll(
    repo: Repository,
    payment: Payment,
    notifier: Notifier,
    name: str,
    course: str,
    instructor: str = "Giảng viên demo",
) -> str:
    if not payment.pay(COURSE_PRICE):
        notifier.send(name, f"Thanh toán {course} thất bại; đăng ký đã hủy.")
        return "Thanh toán thất bại. Không tạo đăng ký."
    repo.save(name, course)
    notifier.send(name, f"Đăng ký {course} thành công. Tiến độ ban đầu: 0%.")
    notifier.send(instructor, f"{name} vừa đăng ký {course}.")
    return "Thanh toán thành công. Đã tạo đăng ký và khởi tạo tiến độ 0%."
