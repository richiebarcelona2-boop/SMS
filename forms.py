from flask_wtf import FlaskForm
from wtforms import (
    StringField,
    PasswordField,
    BooleanField,
    SubmitField,
    TextAreaField,
    SelectField,
    IntegerField,
    DateField,
    FloatField,
)
from wtforms.validators import DataRequired, Email, Length, EqualTo, Optional


class LoginForm(FlaskForm):
    username = StringField("Username", validators=[DataRequired(), Length(max=80)])
    password = PasswordField("Password", validators=[DataRequired()])
    remember = BooleanField("Remember me")
    submit = SubmitField("Login")


class RegistrationForm(FlaskForm):
    username = StringField("Username", validators=[DataRequired(), Length(max=80)])
    email = StringField("Email", validators=[DataRequired(), Email(), Length(max=120)])
    password = PasswordField("Password", validators=[DataRequired(), Length(min=6)])
    confirm = PasswordField("Confirm Password", validators=[DataRequired(), EqualTo("password")])
    first_name = StringField("First Name", validators=[DataRequired(), Length(max=80)])
    last_name = StringField("Last Name", validators=[Optional(), Length(max=80)])
    enrollment_number = StringField("Enrollment Number", validators=[DataRequired(), Length(max=60)])
    department = SelectField("Department", coerce=int, validators=[Optional()])
    submit = SubmitField("Register")


class DepartmentForm(FlaskForm):
    name = StringField("Department Name", validators=[DataRequired(), Length(max=120)])
    description = TextAreaField("Description", validators=[Optional()])
    submit = SubmitField("Save")


class StudentForm(FlaskForm):
    first_name = StringField("First Name", validators=[DataRequired(), Length(max=80)])
    last_name = StringField("Last Name", validators=[DataRequired(), Length(max=80)])
    email = StringField("Email", validators=[DataRequired(), Email(), Length(max=120)])
    enrollment_number = StringField("Enrollment Number", validators=[DataRequired(), Length(max=60)])
    department = SelectField("Department", coerce=int, validators=[Optional()])
    year = StringField("Year", validators=[Optional(), Length(max=20)])
    gender = SelectField("Gender", choices=[("", "Select"), ("Male", "Male"), ("Female", "Female"), ("Other", "Other")], validators=[Optional()])
    phone = StringField("Phone", validators=[Optional(), Length(max=40)])
    address = TextAreaField("Address", validators=[Optional()])
    submit = SubmitField("Save")


class TeacherForm(FlaskForm):
    first_name = StringField("First Name", validators=[DataRequired(), Length(max=80)])
    last_name = StringField("Last Name", validators=[DataRequired(), Length(max=80)])
    email = StringField("Email", validators=[DataRequired(), Email(), Length(max=120)])
    employee_number = StringField("Employee Number", validators=[DataRequired(), Length(max=60)])
    department = SelectField("Department", coerce=int, validators=[Optional()])
    phone = StringField("Phone", validators=[Optional(), Length(max=40)])
    hire_date = DateField("Hire Date", validators=[Optional()])
    submit = SubmitField("Save")


class CourseForm(FlaskForm):
    code = StringField("Course Code", validators=[DataRequired(), Length(max=60)])
    title = StringField("Course Title", validators=[DataRequired(), Length(max=150)])
    description = TextAreaField("Description", validators=[Optional()])
    department = SelectField("Department", coerce=int, validators=[Optional()])
    teacher = SelectField("Teacher", coerce=int, validators=[Optional()])
    credits = IntegerField("Credits", validators=[Optional()])
    submit = SubmitField("Save")


class ClassForm(FlaskForm):
    name = StringField("Class Name", validators=[DataRequired(), Length(max=120)])
    course = SelectField("Course", coerce=int, validators=[Optional()])
    teacher = SelectField("Teacher", coerce=int, validators=[Optional()])
    department = SelectField("Department", coerce=int, validators=[Optional()])
    room = StringField("Room", validators=[Optional(), Length(max=120)])
    schedule = StringField("Schedule", validators=[Optional(), Length(max=120)])
    submit = SubmitField("Save")


class EnrollmentForm(FlaskForm):
    student = SelectField("Student", coerce=int, validators=[DataRequired()])
    course = SelectField("Course", coerce=int, validators=[DataRequired()])
    enrollment_date = DateField("Enrollment Date", validators=[Optional()])
    submit = SubmitField("Enroll")


class AttendanceForm(FlaskForm):
    student = SelectField("Student", coerce=int, validators=[DataRequired()])
    classroom = SelectField("Class", coerce=int, validators=[DataRequired()])
    date = DateField("Date", validators=[Optional()])
    status = SelectField("Status", choices=[("Present", "Present"), ("Absent", "Absent"), ("Late", "Late")], validators=[DataRequired()])
    submit = SubmitField("Record")


class ExamForm(FlaskForm):
    name = StringField("Exam Name", validators=[DataRequired(), Length(max=120)])
    course = SelectField("Course", coerce=int, validators=[DataRequired()])
    date = DateField("Date", validators=[DataRequired()])
    max_marks = IntegerField("Max Marks", validators=[DataRequired()])
    description = TextAreaField("Description", validators=[Optional()])
    submit = SubmitField("Save")


class ResultForm(FlaskForm):
    student = SelectField("Student", coerce=int, validators=[DataRequired()])
    exam = SelectField("Exam", coerce=int, validators=[DataRequired()])
    marks_obtained = FloatField("Marks Obtained", validators=[DataRequired()])
    grade = StringField("Grade", validators=[Optional(), Length(max=20)])
    remarks = TextAreaField("Remarks", validators=[Optional()])
    submit = SubmitField("Save")


class FeeForm(FlaskForm):
    student = SelectField("Student", coerce=int, validators=[DataRequired()])
    term = StringField("Term", validators=[DataRequired(), Length(max=80)])
    amount_due = FloatField("Amount Due", validators=[DataRequired()])
    due_date = DateField("Due Date", validators=[DataRequired()])
    status = SelectField("Status", choices=[("Pending", "Pending"), ("Paid", "Paid"), ("Partial", "Partial")], validators=[DataRequired()])
    submit = SubmitField("Save")


class PaymentForm(FlaskForm):
    fee = SelectField("Fee", coerce=int, validators=[DataRequired()])
    amount = FloatField("Amount", validators=[DataRequired()])
    date = DateField("Date", validators=[DataRequired()])
    method = SelectField("Method", choices=[("Cash", "Cash"), ("Card", "Card"), ("Bank", "Bank Transfer"), ("Other", "Other")], validators=[DataRequired()])
    note = TextAreaField("Note", validators=[Optional()])
    submit = SubmitField("Save")


class TimetableForm(FlaskForm):
    classroom = SelectField("Class", coerce=int, validators=[DataRequired()])
    day_of_week = SelectField("Day of Week", choices=[("Monday", "Monday"), ("Tuesday", "Tuesday"), ("Wednesday", "Wednesday"), ("Thursday", "Thursday"), ("Friday", "Friday"), ("Saturday", "Saturday")], validators=[DataRequired()])
    start_time = StringField("Start Time", validators=[DataRequired(), Length(max=20)])
    end_time = StringField("End Time", validators=[DataRequired(), Length(max=20)])
    location = StringField("Location", validators=[Optional(), Length(max=120)])
    submit = SubmitField("Save")


class UserForm(FlaskForm):
    username = StringField("Username", validators=[DataRequired(), Length(max=80)])
    email = StringField("Email", validators=[DataRequired(), Email(), Length(max=120)])
    password = PasswordField("Password", validators=[Optional(), Length(min=6)])
    role = SelectField("Role", choices=[("admin", "Admin"), ("teacher", "Teacher"), ("student", "Student")], validators=[DataRequired()])
    department = SelectField("Department", coerce=int, validators=[Optional()])
    submit = SubmitField("Create")
