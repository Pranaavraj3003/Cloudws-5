import os
import time
import logging
from flask import Flask, request, jsonify
from flask_sqlalchemy import SQLAlchemy
from sqlalchemy.exc import IntegrityError

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

app = Flask(__name__)

DB_USER = os.environ.get("DB_USER", "postgres")
DB_PASSWORD = os.environ.get("DB_PASSWORD", "postgres")
DB_HOST = os.environ.get("DB_HOST", "db")
DB_PORT = os.environ.get("DB_PORT", "5432")
DB_NAME = os.environ.get("DB_NAME", "studentsdb")

app.config["SQLALCHEMY_DATABASE_URI"] = (
    f"postgresql://{DB_USER}:{DB_PASSWORD}@{DB_HOST}:{DB_PORT}/{DB_NAME}"
)
app.config["SQLALCHEMY_TRACK_MODIFICATIONS"] = False

db = SQLAlchemy(app)

class Student(db.Model):
    __tablename__ = "students"
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), nullable=False)
    student_id = db.Column(db.String(50), unique=True, nullable=True)
    department = db.Column(db.String(100), nullable=True)
    gpa = db.Column(db.Numeric(3, 2), nullable=True)

    def to_dict(self):
        return {
            "id": self.id,
            "name": self.name,
            "student_id": self.student_id,
            "department": self.department,
            "gpa": float(self.gpa) if self.gpa is not None else None,
        }

def wait_for_db(retries=10, delay=3):
    for attempt in range(retries):
        try:
            with app.app_context():
                db.engine.connect()
            logger.info("Database connection established.")
            return
        except Exception as e:
            logger.warning(f"DB not ready (attempt {attempt+1}/{retries}): {e}")
            time.sleep(delay)
    raise RuntimeError("Could not connect to database after multiple retries.")

# Runs at module load — works with Gunicorn AND python app.py
with app.app_context():
    wait_for_db()
    db.create_all()
    logger.info("Database tables created/verified.")

@app.route("/health", methods=["GET"])
def health():
    try:
        db.session.execute(db.text("SELECT 1"))
        db_status = "healthy"
    except Exception:
        db_status = "unhealthy"
    return jsonify({"status": "healthy", "service": "student-service", "db": db_status}), 200

@app.route("/students", methods=["GET"])
def get_students():
    students = Student.query.order_by(Student.id.desc()).all()
    return jsonify([s.to_dict() for s in students])

@app.route("/students/<int:student_id>", methods=["GET"])
def get_student(student_id):
    student = Student.query.get_or_404(student_id)
    return jsonify(student.to_dict())

@app.route("/students/by-student-id/<string:sid>", methods=["GET"])
def get_student_by_sid(sid):
    student = Student.query.filter_by(student_id=sid).first()
    if not student:
        return jsonify({"error": "Student not found"}), 404
    return jsonify(student.to_dict())

@app.route("/students", methods=["POST"])
def create_student():
    data = request.get_json()
    if not data or not data.get("name"):
        return jsonify({"error": "Name is required"}), 400
    gpa = data.get("gpa")
    if gpa is not None:
        try:
            gpa = float(gpa)
            if not (0.0 <= gpa <= 4.0):
                return jsonify({"error": "GPA must be between 0.0 and 4.0"}), 400
        except (ValueError, TypeError):
            return jsonify({"error": "Invalid GPA value"}), 400
    student = Student(
        name=data["name"],
        student_id=data.get("student_id"),
        department=data.get("department"),
        gpa=gpa,
    )
    try:
        db.session.add(student)
        db.session.commit()
        return jsonify(student.to_dict()), 201
    except IntegrityError:
        db.session.rollback()
        return jsonify({"error": "Student ID already exists"}), 409

@app.route("/students/<int:student_id>", methods=["PUT"])
def update_student(student_id):
    student = Student.query.get_or_404(student_id)
    data = request.get_json()
    if "name" in data: student.name = data["name"]
    if "student_id" in data: student.student_id = data["student_id"]
    if "department" in data: student.department = data["department"]
    if "gpa" in data: student.gpa = data["gpa"]
    db.session.commit()
    return jsonify(student.to_dict())

@app.route("/students/<int:student_id>", methods=["DELETE"])
def delete_student(student_id):
    student = Student.query.get_or_404(student_id)
    db.session.delete(student)
    db.session.commit()
    return jsonify({"message": "Student deleted successfully"})

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000, debug=False)
