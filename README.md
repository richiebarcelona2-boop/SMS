# Student Management System (SMS)

A responsive Flask-based Student Management System for managing:
- Departments
- Students
- Teachers
- Courses
- Classes
- Course enrollments
- Attendance
- Exams and results
- Fees and payments
- Timetables
- User accounts with roles

## Setup

1. Activate the virtual environment:
   ```powershell
   .\.venv\Scripts\Activate.ps1
   ```
2. Install dependencies:
   ```powershell
   pip install -r requirements.txt
   ```
3. Run the app:
   ```powershell
   python app.py
   ```
4. Open http://127.0.0.1:5000

## Default admin user

- Username: `admin`
- Password: `admin123`

## Notes

- The app uses SQLite as its database (`sms.db`).
- The system is interactive and responsive using Bootstrap.
- Add departments first, then add students, teachers, courses, and classes.
- Use the dashboard to navigate between management pages.
