from pathlib import Path

from flask import Flask, render_template, request
from services import ApprovedPayment, DeclinedPayment, Notification, SQLiteRepository, enroll

COURSES = {
    1: ("Software Engineering", "Giảng viên An"),
    2: ("Python Programming", "Giảng viên Bình"),
    3: ("Database Design", "Giảng viên Chi"),
}
PAYMENT_STRATEGIES = {"success": ApprovedPayment, "fail": DeclinedPayment}


def create_app(database_path: str | None = None) -> Flask:
    app = Flask(__name__)
    repo = SQLiteRepository(database_path or str(Path(__file__).with_name("lms.db")))

    @app.route("/", methods=["GET", "POST"])
    def home():
        message = ""
        notifier = Notification()
        status = 200
        if request.method == "POST":
            course_id = request.form.get("course", type=int)
            name = request.form.get("name", "").strip()
            strategy = PAYMENT_STRATEGIES.get(request.form.get("payment", ""))
            if course_id not in COURSES or not name or len(name) > 100 or strategy is None:
                message = "Vui lòng nhập tên hợp lệ, chọn khóa học và kịch bản thanh toán."
                status = 400
            else:
                course, instructor = COURSES[course_id]
                message = enroll(repo, strategy(), notifier, name, course, instructor)
        return render_template(
            "index.html", courses=COURSES, rows=repo.list_with_progress(),
            message=message, notifications=notifier.messages,
        ), status

    return app


if __name__ == "__main__":
    create_app().run(port=5000)
