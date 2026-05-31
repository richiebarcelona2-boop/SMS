from datetime import datetime
from flask import Flask, render_template, redirect, url_for, flash, request
from flask_login import LoginManager, login_user, logout_user, login_required, current_user
from werkzeug.security import generate_password_hash, check_password_hash
from models import db, User, Department, Student, Teacher, Course, ClassRoom, StudentCourse, Attendance, Exam, Result, Fee, Payment, Timetable
from forms import (
    LoginForm,
    RegistrationForm,
    DepartmentForm,
    StudentForm,
    TeacherForm,
    CourseForm,
    ClassForm,
    EnrollmentForm,
    AttendanceForm,
    ExamForm,
    ResultForm,
    FeeForm,
    PaymentForm,
    TimetableForm,
    UserForm,
)

app = Flask(__name__)
app.config["SECRET_KEY"] = "change-this-secret"
app.config["SQLALCHEMY_DATABASE_URI"] = "sqlite:///sms.db"
app.config["SQLALCHEMY_TRACK_MODIFICATIONS"] = False

login_manager = LoginManager(app)
login_manager.login_view = "login"

db.init_app(app)


@login_manager.user_loader
def load_user(user_id):
    return User.query.get(int(user_id))


with app.app_context():
    db.create_all()
    if not User.query.filter_by(username="admin").first():
        admin = User(
            username="admin",
            email="admin@example.com",
            role="admin",
            password_hash=generate_password_hash("admin123"),
        )
        db.session.add(admin)
        db.session.commit()


@app.route("/")
def index():
    if current_user.is_authenticated:
        return redirect(url_for("dashboard"))
    return redirect(url_for("login"))


@app.route("/login", methods=["GET", "POST"])
def login():
    form = LoginForm()
    if form.validate_on_submit():
        user = User.query.filter_by(username=form.username.data).first()
        if user and check_password_hash(user.password_hash, form.password.data):
            login_user(user, remember=form.remember.data)
            flash("Welcome back, {}!".format(user.username), "success")
            return redirect(url_for("dashboard"))
        flash("Invalid login credentials.", "danger")
    return render_template("login.html", form=form)


@app.route("/logout")
@login_required
def logout():
    logout_user()
    flash("You have been logged out.", "info")
    return redirect(url_for("login"))


@app.route("/register", methods=["GET", "POST"])
def register():
    form = RegistrationForm()
    form.department.choices = [(0, "None")] + [(d.id, d.name) for d in Department.query.order_by(Department.name)]
    if form.validate_on_submit():
        user = User(
            username=form.username.data,
            email=form.email.data,
            role="student",
            department_id=form.department.data if form.department.data else None,
            password_hash=generate_password_hash(form.password.data),
        )
        db.session.add(user)
        db.session.commit()
        student = Student(
            first_name=form.first_name.data,
            last_name=form.last_name.data,
            email=form.email.data,
            enrollment_number=form.enrollment_number.data,
            department_id=form.department.data if form.department.data else None,
            user_id=user.id,
        )
        db.session.add(student)
        db.session.commit()
        flash("Student account created. Please log in.", "success")
        return redirect(url_for("login"))
    return render_template("register.html", form=form)


@app.route("/dashboard")
@login_required
def dashboard():
    counts = {
        "departments": Department.query.count(),
        "students": Student.query.count(),
        "teachers": Teacher.query.count(),
        "courses": Course.query.count(),
        "classes": ClassRoom.query.count(),
        "attendance": Attendance.query.count(),
        "exams": Exam.query.count(),
        "results": Result.query.count(),
        "fees": Fee.query.count(),
        "payments": Payment.query.count(),
        "timetables": Timetable.query.count(),
        "users": User.query.count(),
    }
    return render_template("dashboard.html", counts=counts)


@app.route("/departments", methods=["GET", "POST"])
@login_required
def departments():
    form = DepartmentForm()
    if form.validate_on_submit():
        department = Department(name=form.name.data, description=form.description.data)
        db.session.add(department)
        db.session.commit()
        flash("Department created.", "success")
        return redirect(url_for("departments"))
    items = Department.query.order_by(Department.name).all()
    return render_template("departments.html", form=form, items=items)


@app.route("/students", methods=["GET", "POST"])
@login_required
def students():
    form = StudentForm()
    form.department.choices = [(0, "None")] + [(d.id, d.name) for d in Department.query.order_by(Department.name)]
    if form.validate_on_submit():
        student = Student(
            first_name=form.first_name.data,
            last_name=form.last_name.data,
            email=form.email.data,
            enrollment_number=form.enrollment_number.data,
            department_id=form.department.data if form.department.data else None,
            year=form.year.data,
            gender=form.gender.data,
            phone=form.phone.data,
            address=form.address.data,
        )
        db.session.add(student)
        db.session.commit()
        flash("Student added.", "success")
        return redirect(url_for("students"))
    items = Student.query.order_by(Student.last_name).all()
    return render_template("students.html", form=form, items=items)


@app.route("/teachers", methods=["GET", "POST"])
@login_required
def teachers():
    form = TeacherForm()
    form.department.choices = [(0, "None")] + [(d.id, d.name) for d in Department.query.order_by(Department.name)]
    if form.validate_on_submit():
        teacher = Teacher(
            first_name=form.first_name.data,
            last_name=form.last_name.data,
            email=form.email.data,
            employee_number=form.employee_number.data,
            department_id=form.department.data if form.department.data else None,
            phone=form.phone.data,
            hire_date=form.hire_date.data,
        )
        db.session.add(teacher)
        db.session.commit()
        flash("Teacher added.", "success")
        return redirect(url_for("teachers"))
    items = Teacher.query.order_by(Teacher.last_name).all()
    return render_template("teachers.html", form=form, items=items)


@app.route("/courses", methods=["GET", "POST"])
@login_required
def courses():
    form = CourseForm()
    form.department.choices = [(0, "None")] + [(d.id, d.name) for d in Department.query.order_by(Department.name)]
    form.teacher.choices = [(0, "None")] + [(t.id, f"{t.first_name} {t.last_name}") for t in Teacher.query.order_by(Teacher.last_name)]
    if form.validate_on_submit():
        course = Course(
            code=form.code.data,
            title=form.title.data,
            description=form.description.data,
            department_id=form.department.data if form.department.data else None,
            teacher_id=form.teacher.data if form.teacher.data else None,
            credits=form.credits.data,
        )
        db.session.add(course)
        db.session.commit()
        flash("Course added.", "success")
        return redirect(url_for("courses"))
    items = Course.query.order_by(Course.title).all()
    return render_template("courses.html", form=form, items=items)


@app.route("/classes", methods=["GET", "POST"])
@login_required
def classes():
    form = ClassForm()
    form.course.choices = [(0, "None")] + [(c.id, c.title) for c in Course.query.order_by(Course.title)]
    form.teacher.choices = [(0, "None")] + [(t.id, f"{t.first_name} {t.last_name}") for t in Teacher.query.order_by(Teacher.last_name)]
    form.department.choices = [(0, "None")] + [(d.id, d.name) for d in Department.query.order_by(Department.name)]
    if form.validate_on_submit():
        classroom = ClassRoom(
            name=form.name.data,
            course_id=form.course.data if form.course.data else None,
            teacher_id=form.teacher.data if form.teacher.data else None,
            department_id=form.department.data if form.department.data else None,
            room=form.room.data,
            schedule=form.schedule.data,
        )
        db.session.add(classroom)
        db.session.commit()
        flash("Class added.", "success")
        return redirect(url_for("classes"))
    items = ClassRoom.query.order_by(ClassRoom.name).all()
    return render_template("classes.html", form=form, items=items)


@app.route("/enroll", methods=["GET", "POST"])
@login_required
def enroll():
    form = EnrollmentForm()
    form.student.choices = [(s.id, f"{s.first_name} {s.last_name}") for s in Student.query.order_by(Student.last_name)]
    form.course.choices = [(c.id, c.title) for c in Course.query.order_by(Course.title)]
    if form.validate_on_submit():
        enrollment = StudentCourse(
            student_id=form.student.data,
            course_id=form.course.data,
            enrollment_date=form.enrollment_date.data,
        )
        db.session.add(enrollment)
        db.session.commit()
        flash("Student enrolled in course.", "success")
        return redirect(url_for("enroll"))
    items = StudentCourse.query.order_by(StudentCourse.enrollment_date.desc()).all()
    return render_template("enroll.html", form=form, items=items)


@app.route("/attendance", methods=["GET", "POST"])
@login_required
def attendance():
    form = AttendanceForm()
    form.student.choices = [(s.id, f"{s.first_name} {s.last_name}") for s in Student.query.order_by(Student.last_name)]
    form.classroom.choices = [(c.id, c.name) for c in ClassRoom.query.order_by(ClassRoom.name)]
    if form.validate_on_submit():
        record = Attendance(
            student_id=form.student.data,
            class_id=form.classroom.data,
            date=form.date.data,
            status=form.status.data,
        )
        db.session.add(record)
        db.session.commit()
        flash("Attendance recorded.", "success")
        return redirect(url_for("attendance"))
    items = Attendance.query.order_by(Attendance.date.desc()).all()
    return render_template("attendance.html", form=form, items=items)


@app.route("/exams", methods=["GET", "POST"])
@login_required
def exams():
    form = ExamForm()
    form.course.choices = [(c.id, c.title) for c in Course.query.order_by(Course.title)]
    if form.validate_on_submit():
        exam = Exam(
            name=form.name.data,
            course_id=form.course.data,
            date=form.date.data,
            max_marks=form.max_marks.data,
            description=form.description.data,
        )
        db.session.add(exam)
        db.session.commit()
        flash("Exam added.", "success")
        return redirect(url_for("exams"))
    items = Exam.query.order_by(Exam.date.desc()).all()
    return render_template("exams.html", form=form, items=items)


@app.route("/results", methods=["GET", "POST"])
@login_required
def results():
    form = ResultForm()
    form.student.choices = [(s.id, f"{s.first_name} {s.last_name}") for s in Student.query.order_by(Student.last_name)]
    form.exam.choices = [(e.id, e.name) for e in Exam.query.order_by(Exam.date.desc())]
    if form.validate_on_submit():
        result = Result(
            student_id=form.student.data,
            exam_id=form.exam.data,
            marks_obtained=form.marks_obtained.data,
            grade=form.grade.data,
            remarks=form.remarks.data,
        )
        db.session.add(result)
        db.session.commit()
        flash("Result recorded.", "success")
        return redirect(url_for("results"))
    items = Result.query.order_by(Result.id.desc()).all()
    return render_template("results.html", form=form, items=items)


@app.route("/fees", methods=["GET", "POST"])
@login_required
def fees():
    form = FeeForm()
    form.student.choices = [(s.id, f"{s.first_name} {s.last_name}") for s in Student.query.order_by(Student.last_name)]
    if form.validate_on_submit():
        fee = Fee(
            student_id=form.student.data,
            term=form.term.data,
            amount_due=form.amount_due.data,
            due_date=form.due_date.data,
            status=form.status.data,
        )
        db.session.add(fee)
        db.session.commit()
        flash("Fee record created.", "success")
        return redirect(url_for("fees"))
    items = Fee.query.order_by(Fee.due_date.desc()).all()
    return render_template("fees.html", form=form, items=items)


@app.route("/payments", methods=["GET", "POST"])
@login_required
def payments():
    form = PaymentForm()
    form.fee.choices = [(f.id, f"{f.student.first_name} {f.student.last_name} - {f.term}") for f in Fee.query.order_by(Fee.due_date.desc())]
    if form.validate_on_submit():
        payment = Payment(
            fee_id=form.fee.data,
            amount=form.amount.data,
            date=form.date.data,
            method=form.method.data,
            note=form.note.data,
        )
        db.session.add(payment)
        db.session.commit()
        flash("Payment recorded.", "success")
        return redirect(url_for("payments"))
    items = Payment.query.order_by(Payment.date.desc()).all()
    return render_template("payments.html", form=form, items=items)


@app.route("/timetable", methods=["GET", "POST"])
@login_required
def timetable():
    form = TimetableForm()
    form.classroom.choices = [(c.id, c.name) for c in ClassRoom.query.order_by(ClassRoom.name)]
    if form.validate_on_submit():
        schedule = Timetable(
            class_id=form.classroom.data,
            day_of_week=form.day_of_week.data,
            start_time=form.start_time.data,
            end_time=form.end_time.data,
            location=form.location.data,
        )
        db.session.add(schedule)
        db.session.commit()
        flash("Timetable entry created.", "success")
        return redirect(url_for("timetable"))
    items = Timetable.query.order_by(Timetable.day_of_week).all()
    return render_template("timetable.html", form=form, items=items)


@app.route("/users", methods=["GET", "POST"])
@login_required
def users():
    form = UserForm()
    form.department.choices = [(0, "None")] + [(d.id, d.name) for d in Department.query.order_by(Department.name)]
    if form.validate_on_submit():
        if not form.password.data:
            flash("Password is required when creating a new user.", "danger")
        else:
            user = User(
                username=form.username.data,
                email=form.email.data,
                role=form.role.data,
                department_id=form.department.data if form.department.data else None,
                password_hash=generate_password_hash(form.password.data),
            )
            db.session.add(user)
            db.session.commit()
            flash("User account created.", "success")
            return redirect(url_for("users"))
    items = User.query.order_by(User.username).all()
    return render_template("users.html", form=form, items=items)


@app.route("/departments/edit/<int:department_id>", methods=["GET", "POST"])
@login_required
def edit_department(department_id):
    department = Department.query.get_or_404(department_id)
    form = DepartmentForm(obj=department)
    if form.validate_on_submit():
        department.name = form.name.data
        department.description = form.description.data
        db.session.commit()
        flash("Department updated.", "success")
        return redirect(url_for("departments"))
    items = Department.query.order_by(Department.name).all()
    return render_template("departments.html", form=form, items=items, editing=True, edit_id=department_id)


@app.route("/departments/delete/<int:department_id>", methods=["POST"])
@login_required
def delete_department(department_id):
    department = Department.query.get_or_404(department_id)
    db.session.delete(department)
    db.session.commit()
    flash("Department deleted.", "info")
    return redirect(url_for("departments"))


@app.route("/students/edit/<int:student_id>", methods=["GET", "POST"])
@login_required
def edit_student(student_id):
    student = Student.query.get_or_404(student_id)
    form = StudentForm(obj=student)
    form.department.choices = [(0, "None")] + [(d.id, d.name) for d in Department.query.order_by(Department.name)]
    if form.validate_on_submit():
        student.first_name = form.first_name.data
        student.last_name = form.last_name.data
        student.email = form.email.data
        student.enrollment_number = form.enrollment_number.data
        student.department_id = form.department.data if form.department.data else None
        student.year = form.year.data
        student.gender = form.gender.data
        student.phone = form.phone.data
        student.address = form.address.data
        db.session.commit()
        flash("Student updated.", "success")
        return redirect(url_for("students"))
    items = Student.query.order_by(Student.last_name).all()
    return render_template("students.html", form=form, items=items, editing=True, edit_id=student_id)


@app.route("/students/delete/<int:student_id>", methods=["POST"])
@login_required
def delete_student(student_id):
    student = Student.query.get_or_404(student_id)
    db.session.delete(student)
    db.session.commit()
    flash("Student deleted.", "info")
    return redirect(url_for("students"))


@app.route("/teachers/edit/<int:teacher_id>", methods=["GET", "POST"])
@login_required
def edit_teacher(teacher_id):
    teacher = Teacher.query.get_or_404(teacher_id)
    form = TeacherForm(obj=teacher)
    form.department.choices = [(0, "None")] + [(d.id, d.name) for d in Department.query.order_by(Department.name)]
    if form.validate_on_submit():
        teacher.first_name = form.first_name.data
        teacher.last_name = form.last_name.data
        teacher.email = form.email.data
        teacher.employee_number = form.employee_number.data
        teacher.department_id = form.department.data if form.department.data else None
        teacher.phone = form.phone.data
        teacher.hire_date = form.hire_date.data
        db.session.commit()
        flash("Teacher updated.", "success")
        return redirect(url_for("teachers"))
    items = Teacher.query.order_by(Teacher.last_name).all()
    return render_template("teachers.html", form=form, items=items, editing=True, edit_id=teacher_id)


@app.route("/teachers/delete/<int:teacher_id>", methods=["POST"])
@login_required
def delete_teacher(teacher_id):
    teacher = Teacher.query.get_or_404(teacher_id)
    db.session.delete(teacher)
    db.session.commit()
    flash("Teacher deleted.", "info")
    return redirect(url_for("teachers"))


@app.route("/courses/edit/<int:course_id>", methods=["GET", "POST"])
@login_required
def edit_course(course_id):
    course = Course.query.get_or_404(course_id)
    form = CourseForm(obj=course)
    form.department.choices = [(0, "None")] + [(d.id, d.name) for d in Department.query.order_by(Department.name)]
    form.teacher.choices = [(0, "None")] + [(t.id, f"{t.first_name} {t.last_name}") for t in Teacher.query.order_by(Teacher.last_name)]
    if form.validate_on_submit():
        course.code = form.code.data
        course.title = form.title.data
        course.description = form.description.data
        course.department_id = form.department.data if form.department.data else None
        course.teacher_id = form.teacher.data if form.teacher.data else None
        course.credits = form.credits.data
        db.session.commit()
        flash("Course updated.", "success")
        return redirect(url_for("courses"))
    items = Course.query.order_by(Course.title).all()
    return render_template("courses.html", form=form, items=items, editing=True, edit_id=course_id)


@app.route("/courses/delete/<int:course_id>", methods=["POST"])
@login_required
def delete_course(course_id):
    course = Course.query.get_or_404(course_id)
    db.session.delete(course)
    db.session.commit()
    flash("Course deleted.", "info")
    return redirect(url_for("courses"))


@app.route("/classes/edit/<int:class_id>", methods=["GET", "POST"])
@login_required
def edit_class(class_id):
    classroom = ClassRoom.query.get_or_404(class_id)
    form = ClassForm(obj=classroom)
    form.course.choices = [(0, "None")] + [(c.id, c.title) for c in Course.query.order_by(Course.title)]
    form.teacher.choices = [(0, "None")] + [(t.id, f"{t.first_name} {t.last_name}") for t in Teacher.query.order_by(Teacher.last_name)]
    form.department.choices = [(0, "None")] + [(d.id, d.name) for d in Department.query.order_by(Department.name)]
    if form.validate_on_submit():
        classroom.name = form.name.data
        classroom.course_id = form.course.data if form.course.data else None
        classroom.teacher_id = form.teacher.data if form.teacher.data else None
        classroom.department_id = form.department.data if form.department.data else None
        classroom.room = form.room.data
        classroom.schedule = form.schedule.data
        db.session.commit()
        flash("Class updated.", "success")
        return redirect(url_for("classes"))
    items = ClassRoom.query.order_by(ClassRoom.name).all()
    return render_template("classes.html", form=form, items=items, editing=True, edit_id=class_id)


@app.route("/classes/delete/<int:class_id>", methods=["POST"])
@login_required
def delete_class(class_id):
    classroom = ClassRoom.query.get_or_404(class_id)
    db.session.delete(classroom)
    db.session.commit()
    flash("Class deleted.", "info")
    return redirect(url_for("classes"))


@app.route("/enroll/edit/<int:enrollment_id>", methods=["GET", "POST"])
@login_required
def edit_enrollment(enrollment_id):
    enrollment = StudentCourse.query.get_or_404(enrollment_id)
    form = EnrollmentForm(obj=enrollment)
    form.student.choices = [(s.id, f"{s.first_name} {s.last_name}") for s in Student.query.order_by(Student.last_name)]
    form.course.choices = [(c.id, c.title) for c in Course.query.order_by(Course.title)]
    if form.validate_on_submit():
        enrollment.student_id = form.student.data
        enrollment.course_id = form.course.data
        enrollment.enrollment_date = form.enrollment_date.data
        db.session.commit()
        flash("Enrollment updated.", "success")
        return redirect(url_for("enroll"))
    items = StudentCourse.query.order_by(StudentCourse.enrollment_date.desc()).all()
    return render_template("enroll.html", form=form, items=items, editing=True, edit_id=enrollment_id)


@app.route("/enroll/delete/<int:enrollment_id>", methods=["POST"])
@login_required
def delete_enrollment(enrollment_id):
    enrollment = StudentCourse.query.get_or_404(enrollment_id)
    db.session.delete(enrollment)
    db.session.commit()
    flash("Enrollment deleted.", "info")
    return redirect(url_for("enroll"))


@app.route("/attendance/edit/<int:attendance_id>", methods=["GET", "POST"])
@login_required
def edit_attendance(attendance_id):
    record = Attendance.query.get_or_404(attendance_id)
    form = AttendanceForm(obj=record)
    form.student.choices = [(s.id, f"{s.first_name} {s.last_name}") for s in Student.query.order_by(Student.last_name)]
    form.classroom.choices = [(c.id, c.name) for c in ClassRoom.query.order_by(ClassRoom.name)]
    if form.validate_on_submit():
        record.student_id = form.student.data
        record.class_id = form.classroom.data
        record.date = form.date.data
        record.status = form.status.data
        db.session.commit()
        flash("Attendance updated.", "success")
        return redirect(url_for("attendance"))
    items = Attendance.query.order_by(Attendance.date.desc()).all()
    return render_template("attendance.html", form=form, items=items, editing=True, edit_id=attendance_id)


@app.route("/attendance/delete/<int:attendance_id>", methods=["POST"])
@login_required
def delete_attendance(attendance_id):
    record = Attendance.query.get_or_404(attendance_id)
    db.session.delete(record)
    db.session.commit()
    flash("Attendance deleted.", "info")
    return redirect(url_for("attendance"))


@app.route("/exams/edit/<int:exam_id>", methods=["GET", "POST"])
@login_required
def edit_exam(exam_id):
    exam = Exam.query.get_or_404(exam_id)
    form = ExamForm(obj=exam)
    form.course.choices = [(c.id, c.title) for c in Course.query.order_by(Course.title)]
    if form.validate_on_submit():
        exam.name = form.name.data
        exam.course_id = form.course.data
        exam.date = form.date.data
        exam.max_marks = form.max_marks.data
        exam.description = form.description.data
        db.session.commit()
        flash("Exam updated.", "success")
        return redirect(url_for("exams"))
    items = Exam.query.order_by(Exam.date.desc()).all()
    return render_template("exams.html", form=form, items=items, editing=True, edit_id=exam_id)


@app.route("/exams/delete/<int:exam_id>", methods=["POST"])
@login_required
def delete_exam(exam_id):
    exam = Exam.query.get_or_404(exam_id)
    db.session.delete(exam)
    db.session.commit()
    flash("Exam deleted.", "info")
    return redirect(url_for("exams"))


@app.route("/results/edit/<int:result_id>", methods=["GET", "POST"])
@login_required
def edit_result(result_id):
    result = Result.query.get_or_404(result_id)
    form = ResultForm(obj=result)
    form.student.choices = [(s.id, f"{s.first_name} {s.last_name}") for s in Student.query.order_by(Student.last_name)]
    form.exam.choices = [(e.id, e.name) for e in Exam.query.order_by(Exam.date.desc())]
    if form.validate_on_submit():
        result.student_id = form.student.data
        result.exam_id = form.exam.data
        result.marks_obtained = form.marks_obtained.data
        result.grade = form.grade.data
        result.remarks = form.remarks.data
        db.session.commit()
        flash("Result updated.", "success")
        return redirect(url_for("results"))
    items = Result.query.order_by(Result.id.desc()).all()
    return render_template("results.html", form=form, items=items, editing=True, edit_id=result_id)


@app.route("/results/delete/<int:result_id>", methods=["POST"])
@login_required
def delete_result(result_id):
    result = Result.query.get_or_404(result_id)
    db.session.delete(result)
    db.session.commit()
    flash("Result deleted.", "info")
    return redirect(url_for("results"))


@app.route("/fees/edit/<int:fee_id>", methods=["GET", "POST"])
@login_required
def edit_fee(fee_id):
    fee = Fee.query.get_or_404(fee_id)
    form = FeeForm(obj=fee)
    form.student.choices = [(s.id, f"{s.first_name} {s.last_name}") for s in Student.query.order_by(Student.last_name)]
    if form.validate_on_submit():
        fee.student_id = form.student.data
        fee.term = form.term.data
        fee.amount_due = form.amount_due.data
        fee.due_date = form.due_date.data
        fee.status = form.status.data
        db.session.commit()
        flash("Fee updated.", "success")
        return redirect(url_for("fees"))
    items = Fee.query.order_by(Fee.due_date.desc()).all()
    return render_template("fees.html", form=form, items=items, editing=True, edit_id=fee_id)


@app.route("/fees/delete/<int:fee_id>", methods=["POST"])
@login_required
def delete_fee(fee_id):
    fee = Fee.query.get_or_404(fee_id)
    db.session.delete(fee)
    db.session.commit()
    flash("Fee deleted.", "info")
    return redirect(url_for("fees"))


@app.route("/payments/edit/<int:payment_id>", methods=["GET", "POST"])
@login_required
def edit_payment(payment_id):
    payment = Payment.query.get_or_404(payment_id)
    form = PaymentForm(obj=payment)
    form.fee.choices = [(f.id, f"{f.student.first_name} {f.student.last_name} - {f.term}") for f in Fee.query.order_by(Fee.due_date.desc())]
    if form.validate_on_submit():
        payment.fee_id = form.fee.data
        payment.amount = form.amount.data
        payment.date = form.date.data
        payment.method = form.method.data
        payment.note = form.note.data
        db.session.commit()
        flash("Payment updated.", "success")
        return redirect(url_for("payments"))
    items = Payment.query.order_by(Payment.date.desc()).all()
    return render_template("payments.html", form=form, items=items, editing=True, edit_id=payment_id)


@app.route("/payments/delete/<int:payment_id>", methods=["POST"])
@login_required
def delete_payment(payment_id):
    payment = Payment.query.get_or_404(payment_id)
    db.session.delete(payment)
    db.session.commit()
    flash("Payment deleted.", "info")
    return redirect(url_for("payments"))


@app.route("/timetable/edit/<int:timetable_id>", methods=["GET", "POST"])
@login_required
def edit_timetable(timetable_id):
    schedule = Timetable.query.get_or_404(timetable_id)
    form = TimetableForm(obj=schedule)
    form.classroom.choices = [(c.id, c.name) for c in ClassRoom.query.order_by(ClassRoom.name)]
    if form.validate_on_submit():
        schedule.class_id = form.classroom.data
        schedule.day_of_week = form.day_of_week.data
        schedule.start_time = form.start_time.data
        schedule.end_time = form.end_time.data
        schedule.location = form.location.data
        db.session.commit()
        flash("Timetable updated.", "success")
        return redirect(url_for("timetable"))
    items = Timetable.query.order_by(Timetable.day_of_week).all()
    return render_template("timetable.html", form=form, items=items, editing=True, edit_id=timetable_id)


@app.route("/timetable/delete/<int:timetable_id>", methods=["POST"])
@login_required
def delete_timetable(timetable_id):
    schedule = Timetable.query.get_or_404(timetable_id)
    db.session.delete(schedule)
    db.session.commit()
    flash("Timetable deleted.", "info")
    return redirect(url_for("timetable"))


@app.route("/users/edit/<int:user_id>", methods=["GET", "POST"])
@login_required
def edit_user(user_id):
    user = User.query.get_or_404(user_id)
    form = UserForm(obj=user)
    form.department.choices = [(0, "None")] + [(d.id, d.name) for d in Department.query.order_by(Department.name)]
    if form.validate_on_submit():
        user.username = form.username.data
        user.email = form.email.data
        user.role = form.role.data
        user.department_id = form.department.data if form.department.data else None
        if form.password.data:
            user.password_hash = generate_password_hash(form.password.data)
        db.session.commit()
        flash("User updated.", "success")
        return redirect(url_for("users"))
    items = User.query.order_by(User.username).all()
    return render_template("users.html", form=form, items=items, editing=True, edit_id=user_id)


@app.route("/users/delete/<int:user_id>", methods=["POST"])
@login_required
def delete_user(user_id):
    user = User.query.get_or_404(user_id)
    db.session.delete(user)
    db.session.commit()
    flash("User deleted.", "info")
    return redirect(url_for("users"))


if __name__ == "__main__":
    app.run(debug=True)
