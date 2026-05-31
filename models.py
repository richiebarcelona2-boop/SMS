from flask_sqlalchemy import SQLAlchemy
from flask_login import UserMixin
from datetime import date

db = SQLAlchemy()


class Department(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(120), unique=True, nullable=False)
    description = db.Column(db.Text)
    students = db.relationship("Student", backref="department", lazy=True)
    teachers = db.relationship("Teacher", backref="department", lazy=True)
    courses = db.relationship("Course", backref="department", lazy=True)
    classes = db.relationship("ClassRoom", backref="department", lazy=True)

    def __repr__(self):
        return f"<Department {self.name}>"


class User(db.Model, UserMixin):
    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(80), unique=True, nullable=False)
    email = db.Column(db.String(120), unique=True, nullable=False)
    password_hash = db.Column(db.String(256), nullable=False)
    role = db.Column(db.String(30), nullable=False, default="student")
    department_id = db.Column(db.Integer, db.ForeignKey("department.id"), nullable=True)
    student = db.relationship("Student", backref="user", uselist=False)
    teacher = db.relationship("Teacher", backref="user", uselist=False)

    def __repr__(self):
        return f"<User {self.username} ({self.role})>"


class Student(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    first_name = db.Column(db.String(80), nullable=False)
    last_name = db.Column(db.String(80), nullable=False)
    email = db.Column(db.String(120), unique=True, nullable=False)
    enrollment_number = db.Column(db.String(60), unique=True, nullable=False)
    department_id = db.Column(db.Integer, db.ForeignKey("department.id"), nullable=True)
    year = db.Column(db.String(20), nullable=True)
    gender = db.Column(db.String(20), nullable=True)
    dob = db.Column(db.Date, nullable=True)
    phone = db.Column(db.String(40), nullable=True)
    address = db.Column(db.String(255), nullable=True)
    user_id = db.Column(db.Integer, db.ForeignKey("user.id"), nullable=True)
    courses = db.relationship("StudentCourse", backref="student", lazy=True)
    attendance_records = db.relationship("Attendance", backref="student", lazy=True)
    results = db.relationship("Result", backref="student", lazy=True)
    fees = db.relationship("Fee", backref="student", lazy=True)

    def __repr__(self):
        return f"<Student {self.first_name} {self.last_name}>"


class Teacher(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    first_name = db.Column(db.String(80), nullable=False)
    last_name = db.Column(db.String(80), nullable=False)
    email = db.Column(db.String(120), unique=True, nullable=False)
    employee_number = db.Column(db.String(60), unique=True, nullable=False)
    department_id = db.Column(db.Integer, db.ForeignKey("department.id"), nullable=True)
    phone = db.Column(db.String(40), nullable=True)
    hire_date = db.Column(db.Date, nullable=True)
    user_id = db.Column(db.Integer, db.ForeignKey("user.id"), nullable=True)
    courses = db.relationship("Course", backref="teacher", lazy=True)
    classes = db.relationship("ClassRoom", backref="teacher", lazy=True)

    def __repr__(self):
        return f"<Teacher {self.first_name} {self.last_name}>"


class Course(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    code = db.Column(db.String(60), unique=True, nullable=False)
    title = db.Column(db.String(150), nullable=False)
    description = db.Column(db.Text, nullable=True)
    department_id = db.Column(db.Integer, db.ForeignKey("department.id"), nullable=True)
    teacher_id = db.Column(db.Integer, db.ForeignKey("teacher.id"), nullable=True)
    credits = db.Column(db.Integer, default=0)
    enrollments = db.relationship("StudentCourse", backref="course", lazy=True)
    exams = db.relationship("Exam", backref="course", lazy=True)

    def __repr__(self):
        return f"<Course {self.code} - {self.title}>"


class ClassRoom(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(120), nullable=False)
    course_id = db.Column(db.Integer, db.ForeignKey("course.id"), nullable=True)
    teacher_id = db.Column(db.Integer, db.ForeignKey("teacher.id"), nullable=True)
    department_id = db.Column(db.Integer, db.ForeignKey("department.id"), nullable=True)
    room = db.Column(db.String(120), nullable=True)
    schedule = db.Column(db.String(120), nullable=True)
    attendances = db.relationship("Attendance", backref="classroom", lazy=True)
    timetable_entries = db.relationship("Timetable", backref="classroom", lazy=True)

    def __repr__(self):
        return f"<Class {self.name}>"


class StudentCourse(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    student_id = db.Column(db.Integer, db.ForeignKey("student.id"), nullable=False)
    course_id = db.Column(db.Integer, db.ForeignKey("course.id"), nullable=False)
    enrollment_date = db.Column(db.Date, nullable=False, default=date.today)

    def __repr__(self):
        return f"<Enrollment {self.student_id} in {self.course_id}>"


class Attendance(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    student_id = db.Column(db.Integer, db.ForeignKey("student.id"), nullable=False)
    class_id = db.Column(db.Integer, db.ForeignKey("class_room.id"), nullable=False)
    date = db.Column(db.Date, nullable=False, default=date.today)
    status = db.Column(db.String(30), nullable=False)

    def __repr__(self):
        return f"<Attendance {self.student_id} {self.date} {self.status}>"


class Exam(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(120), nullable=False)
    course_id = db.Column(db.Integer, db.ForeignKey("course.id"), nullable=False)
    date = db.Column(db.Date, nullable=False)
    max_marks = db.Column(db.Integer, nullable=False)
    description = db.Column(db.Text, nullable=True)
    results = db.relationship("Result", backref="exam", lazy=True)

    def __repr__(self):
        return f"<Exam {self.name} for {self.course_id}>"


class Result(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    student_id = db.Column(db.Integer, db.ForeignKey("student.id"), nullable=False)
    exam_id = db.Column(db.Integer, db.ForeignKey("exam.id"), nullable=False)
    marks_obtained = db.Column(db.Float, nullable=False)
    grade = db.Column(db.String(20), nullable=True)
    remarks = db.Column(db.String(255), nullable=True)

    def __repr__(self):
        return f"<Result {self.student_id} {self.exam_id}>"


class Fee(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    student_id = db.Column(db.Integer, db.ForeignKey("student.id"), nullable=False)
    term = db.Column(db.String(80), nullable=False)
    amount_due = db.Column(db.Float, nullable=False)
    due_date = db.Column(db.Date, nullable=False)
    status = db.Column(db.String(40), nullable=False, default="Pending")
    payments = db.relationship("Payment", backref="fee", lazy=True)

    def __repr__(self):
        return f"<Fee {self.student_id} {self.term}>"


class Payment(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    fee_id = db.Column(db.Integer, db.ForeignKey("fee.id"), nullable=False)
    amount = db.Column(db.Float, nullable=False)
    date = db.Column(db.Date, nullable=False)
    method = db.Column(db.String(80), nullable=False)
    note = db.Column(db.String(255), nullable=True)

    def __repr__(self):
        return f"<Payment {self.amount} for fee {self.fee_id}>"


class Timetable(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    class_id = db.Column(db.Integer, db.ForeignKey("class_room.id"), nullable=False)
    day_of_week = db.Column(db.String(30), nullable=False)
    start_time = db.Column(db.String(20), nullable=False)
    end_time = db.Column(db.String(20), nullable=False)
    location = db.Column(db.String(120), nullable=True)

    def __repr__(self):
        return f"<Timetable {self.class_id} {self.day_of_week}>"
