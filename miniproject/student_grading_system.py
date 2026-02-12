import sqlite3
from tabulate import tabulate
BOLD = "\033[1m"
RESET = "\033[0m"
UNDERLINE = "\033[4m"
conn = sqlite3.connect("student_grading_system.db")
cursor = conn.cursor()
cursor.execute("""
CREATE TABLE IF NOT EXISTS students(
    student_id INTEGER PRIMARY KEY AUTOINCREMENT,
    name TEXT,
    roll_no TEXT UNIQUE,
    student_class TEXT
)
""")

cursor.execute("""
CREATE TABLE IF NOT EXISTS subjects(
    subject_id INTEGER PRIMARY KEY AUTOINCREMENT,
    subject_name TEXT UNIQUE
)
""")

cursor.execute("""
CREATE TABLE IF NOT EXISTS grades(
    grade_id INTEGER PRIMARY KEY AUTOINCREMENT,
    student_id INTEGER,
    subject_id INTEGER,
    marks INTEGER
)
""")

cursor.execute("""
CREATE TABLE IF NOT EXISTS sports_activities(
    sport_id INTEGER PRIMARY KEY AUTOINCREMENT,
    student_id INTEGER,
    sport_name TEXT,
    bonus_marks INTEGER
)
""")

cursor.execute("""
CREATE TABLE IF NOT EXISTS users(
    user_id INTEGER PRIMARY KEY AUTOINCREMENT,
    username TEXT UNIQUE,
    password TEXT,
    role TEXT
)
""")
conn.commit()
def create_admin():
    cursor.execute("SELECT * FROM users WHERE username='admin'")
    if not cursor.fetchone():
        cursor.execute(
            "INSERT INTO users (username,password,role) VALUES (?,?,?)",
            ("admin", "admin123", "admin")
        )
        conn.commit()

create_admin()
def calculate_grade(marks):
    if marks >= 90: return "A+"
    elif marks >= 80: return "A"
    elif marks >= 70: return "B+"
    elif marks >= 60: return "B"
    elif marks >= 50: return "C+"
    else: return "F"

def overall_grade_from_percentage(percent):
    if percent >= 90:
        return "A+", " CONGRATULATIONS EXCELLENT RESULT"
    elif percent >= 80:
        return "A", " VERY GOOD PERFORMANCE"
    elif percent >= 70:
        return "B+", " GOOD RESULT"
    elif percent >= 60:
        return "B", "SATISFACTORY"
    elif percent >= 50:
        return "C+", "JUST PASS"
    else:
        return "F", "FAIL NEED IMPROVEMENT"
def add_teacher():
    try:
        u = input("Teacher Username: ")
        p = input("Teacher Password: ")
        cursor.execute(
            "INSERT INTO users (username,password,role) VALUES (?,?,?)",
            (u, p, "teacher")
        )
        conn.commit()
        print("Teacher account created")
    except sqlite3.IntegrityError:
        print(" Username already exists")

def add_student():
    try:
        name = input("Name: ")
        roll = input("Roll No: ")
        cls = input("Class: ")
        username = input("Student Username: ")

        cursor.execute(
            "INSERT INTO students (name, roll_no, student_class) VALUES (?,?,?)",
            (name, roll, cls)
        )
        cursor.execute(
            "INSERT INTO users (username, password, role) VALUES (?,?,?)",
            (username, roll, "student")
        )
        conn.commit()
        print(" Student added successfully")
    except sqlite3.IntegrityError:
        print(" Roll No or Username already exists")

def view_students():
    cursor.execute("SELECT student_id,name,roll_no,student_class FROM students")
    print(tabulate(cursor.fetchall(),
                   headers=["ID","Name","Roll","Class"],
                   tablefmt="grid"))

def delete_student():
    roll = input("Roll No: ")
    cursor.execute("DELETE FROM students WHERE roll_no=?", (roll,))
    cursor.execute("DELETE FROM users WHERE password=?", (roll,))
    conn.commit()
    print(" Student deleted")
def add_subject():
    try:
        sub = input("Subject Name: ")
        cursor.execute("INSERT INTO subjects (subject_name) VALUES (?)", (sub,))
        conn.commit()
        print(" Subject added")
    except sqlite3.IntegrityError:
        print("Subject already exists")

def add_marks():
    roll = input("Roll No: ")
    cursor.execute("SELECT student_id FROM students WHERE roll_no=?", (roll,))
    stu = cursor.fetchone()
    if not stu:
        print(" Student not found")
        return

    cursor.execute("SELECT * FROM subjects")
    subjects = cursor.fetchall()

    for s in subjects:
        marks = int(input(f"{s[1]} marks (0-100): "))
        if marks < 0 or marks > 100:
            print(" Invalid marks")
            return
        cursor.execute(
            "INSERT INTO grades (student_id,subject_id,marks) VALUES (?,?,?)",
            (stu[0], s[0], marks)
        )
    conn.commit()
    print(" Marks added")

def add_sports():
    roll = input("Roll No: ")
    cursor.execute("SELECT student_id FROM students WHERE roll_no=?", (roll,))
    stu = cursor.fetchone()
    if not stu:
        print(" Student not found")
        return

    sport = input("Sport Name: ")
    bonus = int(input("Bonus Marks (0-25): "))
    if bonus < 0 or bonus > 25:
        print(" Invalid bonus")
        return

    cursor.execute(
        "INSERT INTO sports_activities (student_id,sport_name,bonus_marks) VALUES (?,?,?)",
        (stu[0], sport, bonus)
    )
    conn.commit()
    print(" Sports bonus added")
def show_result(roll):
    cursor.execute(
        "SELECT student_id, name, student_class FROM students WHERE roll_no=?",
        (roll,)
    )
    stu = cursor.fetchone()

    if not stu:
        print("Student not found")
        return

    student_id, name, cls = stu

    cursor.execute("""
        SELECT subjects.subject_name, grades.marks
        FROM grades
        JOIN subjects ON grades.subject_id = subjects.subject_id
        WHERE grades.student_id=?
    """, (student_id,))
    subjects = cursor.fetchall()
    if not subjects:
        print("\n⚠ RESULT NOT PUBLISHED YET ⚠")
        print("Please contact your class teacher.")
        return

    total = 0
    max_marks = len(subjects) * 100
    table = []
    failed_subjects = []

    for subject, marks in subjects:
        total += marks
        grade = calculate_grade(marks)
        result = "PASS" if marks >= 50 else "FAIL"

        if marks < 50:
            failed_subjects.append(subject)

        table.append([subject, marks, 100, grade, result])
    cursor.execute(
        "SELECT sport_name, bonus_marks FROM sports_activities WHERE student_id=?",
        (student_id,)
    )
    sport = cursor.fetchone()
    sport_name, bonus = sport if sport else ("None", 0)

    percentage = (total + bonus) / (max_marks + 25) * 100

    print("\n" + "=" * 70)
    print(BOLD + "STUDENT RESULT CARD".center(70) + RESET)
    print("=" * 70)
    print(f"Name       : {name}")
    print(f"Roll No    : {roll}")
    print(f"Class      : {cls}")

    print("\nSUBJECT MARK DETAILS")
    print(tabulate(
        table,
        headers=["Subject", "Marks", "Max", "Grade", "Result"],
        tablefmt="grid"
    ))

    print("\nSPORTS ACTIVITY BONUS")
    print(tabulate(
        [[sport_name, bonus, 25]],
        headers=["Sport", "Bonus Marks", "Max"],
        tablefmt="grid"
    ))

    print("\nCALCULATION SUMMARY")
    print("-" * 70)
    print(f"Subject Total Marks : {total} / {max_marks}")
    print(f"Sports Bonus Marks  : +{bonus}")
    print(f"Grand Total Marks   : {total + bonus} / {max_marks + 25}")
    print(f"Percentage Formula  : (Subject Total + Bonus) / Max × 100")
    print(f"Calculated Percent  : {round(percentage, 2)} %")


    if failed_subjects:
        print("\nFINAL RESULT : FAIL")
        print("FAILED SUBJECT(S):", ", ".join(failed_subjects))
        print("MESSAGE : Improve the above subject(s)")
    else:
        grade, message = overall_grade_from_percentage(percentage)
        print("\nFINAL RESULT : PASS")
        print(f"FINAL GRADE : {grade}")
        print(f"MESSAGE     : {message}")

    print("=" * 70)
    print("\nRESULT RULES")
    print("-" * 70)
    print("1. Minimum pass mark per subject is 50")
    print("2. If ANY ONE subject is failed → FINAL RESULT = FAIL")
    print("3. Sports bonus adds marks but cannot change FAIL to PASS")
    print("4. Final grade is based on percentage")
def login(role):
    u = input("Username: ")
    p = input("Password: ")

    cursor.execute(
        "SELECT * FROM users WHERE username=? AND password=? AND role=?",
        (u, p, role)
    )
    user = cursor.fetchone()

    if not user:
        print("\nINVALID USERNAME OR PASSWORD\n")
        return False

    print("\n LOGIN SUCCESSFUL\n")
    return True
def student_login():
    u = input("Username: ")
    p = input("Password (Roll No): ")

    cursor.execute(
        "SELECT * FROM users WHERE username=? AND password=? AND role='student'",
        (u, p)
    )
    user = cursor.fetchone()

    if not user:
        print("\n INVALID USERNAME OR PASSWORD\n")
        return

    print("\n LOGIN SUCCESSFUL\n")
    student_menu(p)   
def admin_menu():
    while True:
        print(tabulate([
            [1, "Add Teacher"],
            [2, "Add Student"],
            [3, "View Students"],
            [4, "Delete Student"],
            [5, "Logout"]
        ], headers=["No", "Admin Menu"], tablefmt="grid"))

        ch = input("Enter Choice: ")

        if ch == "1": add_teacher()
        elif ch == "2": add_student()
        elif ch == "3": view_students()
        elif ch == "4": delete_student()
        elif ch == "5": break
        else:
            print(" Invalid choice")


def teacher_menu():
    while True:
        print(tabulate([
            [1, "Add Subject"],
            [2, "Add Marks"],
            [3, "Add Sports"],
            [4, "Show Result"],
            [5, "Logout"]
        ], headers=["No", "Teacher Menu"], tablefmt="grid"))

        ch = input("Enter Choice: ")

        if ch == "1": add_subject()
        elif ch == "2": add_marks()
        elif ch == "3": add_sports()
        elif ch == "4": show_result(input("Roll No: "))
        elif ch == "5": break
        else:
            print("Invalid choice")

def student_menu(roll):
    while True:
        print(tabulate([
            [1, "View Result"],
            [2, "Logout"]
        ], headers=["No", "Student Menu"], tablefmt="grid"))

        ch = input("Enter Choice: ")

        if ch == "1":
            show_result(roll)
        elif ch == "2":
            break
        else:
            print(" Invalid choice")



while True:
    print("\n" + "="*60)
    print("★ ★ ★  STUDENT GRADING SYSTEM  ★ ★ ★".center(60))
    print("10th STANDARD – ACADEMIC MANAGEMENT SYSTEM".center(60))
    print("="*60)

    print("\n" + "-"*40)
    print("1. Admin Login")
    print("2. Teacher Login")
    print("3. Student Login")
    print("4. Exit")
    print("-"*40)

    ch = input("Enter Choice: ")

    if ch == "1":
        if login("admin"):
            admin_menu()

    elif ch == "2":
        if login("teacher"):
            teacher_menu()

    elif ch == "3":
        student_login()

    elif ch == "4":
        print("Exiting system...")
        break

    else:
        print(" Invalid choice, try again")
