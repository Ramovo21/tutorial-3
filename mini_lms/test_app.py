import tempfile
import unittest
from pathlib import Path

from app import create_app
from services import SQLiteRepository


class AppTests(unittest.TestCase):
    def setUp(self):
        self.directory = tempfile.TemporaryDirectory()
        self.addCleanup(self.directory.cleanup)
        self.path = str(Path(self.directory.name) / "web.db")
        app = create_app(self.path)
        app.config["TESTING"] = True
        self.client = app.test_client()

    def test_home_renders_course_names(self):
        response = self.client.get("/")
        self.assertEqual(response.status_code, 200)
        self.assertIn("Software Engineering", response.get_data(as_text=True))
        self.assertIn("Đăng ký khóa học", response.get_data(as_text=True))

    def test_failed_payment_then_successful_retry(self):
        data = {"name": "An", "course": "1", "payment": "fail"}
        response = self.client.post("/", data=data)
        self.assertEqual(response.status_code, 200)
        self.assertIn("đăng ký đã hủy", response.get_data(as_text=True))
        self.assertEqual(SQLiteRepository(self.path).list(), [])
        response = self.client.post("/", data={**data, "payment": "success"})
        self.assertEqual(response.status_code, 200)
        self.assertIn("Giảng viên An", response.get_data(as_text=True))
        self.assertEqual(SQLiteRepository(self.path).list_with_progress(), [("An", "Software Engineering", 0)])

    def test_invalid_input_does_not_create_registration(self):
        valid = {"name": "An", "course": "1", "payment": "success"}
        for payload in (
            {}, {**valid, "course": "abc"}, {**valid, "course": "999"},
            {**valid, "name": " "}, {**valid, "name": "a" * 101},
            {**valid, "payment": "unknown"},
        ):
            with self.subTest(payload=payload):
                self.assertEqual(self.client.post("/", data=payload).status_code, 400)
        self.assertEqual(SQLiteRepository(self.path).list(), [])

    def test_user_input_is_html_escaped(self):
        response = self.client.post("/", data={
            "name": "<script>alert(1)</script>", "course": "1", "payment": "success",
        })
        self.assertEqual(response.status_code, 200)
        self.assertNotIn("<script>alert(1)</script>", response.get_data(as_text=True))
        self.assertIn("&lt;script&gt;", response.get_data(as_text=True))


if __name__ == "__main__":
    unittest.main()
