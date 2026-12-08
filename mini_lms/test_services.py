import sqlite3
import tempfile
import unittest
from contextlib import closing
from pathlib import Path
from unittest.mock import Mock

from services import (
    COURSE_PRICE, ApprovedPayment, DeclinedPayment, Notification,
    SQLiteRepository, enroll,
)


class EnrollmentTests(unittest.TestCase):
    def test_failure_notifies_student_without_saving(self):
        with tempfile.TemporaryDirectory() as directory:
            repo = SQLiteRepository(str(Path(directory) / "test.db"))
            notifier = Notification()
            enroll(repo, DeclinedPayment(), notifier, "A", "Python", "Teacher")
            self.assertEqual(repo.list(), [])
            self.assertEqual([recipient for recipient, _ in notifier.messages], ["A"])
            self.assertIn("thất bại", notifier.messages[0][1])

    def test_success_initializes_progress_and_notifies_both_people(self):
        with tempfile.TemporaryDirectory() as directory:
            repo = SQLiteRepository(str(Path(directory) / "test.db"))
            notifier = Notification()
            enroll(repo, ApprovedPayment(), notifier, "A", "Python", "Teacher")
            self.assertEqual(repo.list_with_progress(), [("A", "Python", 0)])
            self.assertEqual([recipient for recipient, _ in notifier.messages], ["A", "Teacher"])

    def test_charge_then_save_then_notifications(self):
        calls = Mock()
        calls.payment.pay.return_value = True
        enroll(calls.repository, calls.payment, calls.notifier, "A", "Python", "Teacher")
        self.assertEqual([call[0] for call in calls.mock_calls], [
            "payment.pay", "repository.save", "notifier.send", "notifier.send",
        ])
        calls.payment.pay.assert_called_once_with(COURSE_PRICE)

    def test_storage_failure_does_not_send_success_notifications(self):
        repo, notifier = Mock(), Mock()
        repo.save.side_effect = sqlite3.OperationalError("unavailable")
        with self.assertRaises(sqlite3.OperationalError):
            enroll(repo, ApprovedPayment(), notifier, "A", "Python")
        notifier.send.assert_not_called()

    def test_existing_database_is_migrated_without_losing_rows(self):
        with tempfile.TemporaryDirectory() as directory:
            path = str(Path(directory) / "old.db")
            with closing(sqlite3.connect(path)) as db, db:
                db.execute("CREATE TABLE enrollment (name TEXT, course TEXT)")
                db.execute("INSERT INTO enrollment VALUES ('Old student', 'Python')")
            repo = SQLiteRepository(path)
            self.assertEqual(repo.list_with_progress(), [("Old student", "Python", 0)])
            repo.save("New student", "SQL")
            self.assertEqual(len(SQLiteRepository(path).list()), 2)

    def test_sql_parameters_preserve_untrusted_names_as_data(self):
        with tempfile.TemporaryDirectory() as directory:
            repo = SQLiteRepository(str(Path(directory) / "test.db"))
            name = "O'Brien'); DROP TABLE enrollment; --"
            repo.save(name, "Python")
            self.assertEqual(repo.list(), [(name, "Python")])


if __name__ == "__main__":
    unittest.main()
