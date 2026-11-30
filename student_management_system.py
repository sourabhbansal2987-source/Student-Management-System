"""
========================================================
   STUDENT MANAGEMENT SYSTEM
   A console-based application for managing student records
   Concepts covered: Variables, Data Types, Operators,
   Conditional Statements, Loops, Functions, Lists,
   Dictionaries, File Handling, Exception Handling,
   Modules, OOP, Menu-Driven Programming
========================================================
"""

# ──────────────────────────────────────────────────────
# MODULE IMPORTS (Modules concept)
# ──────────────────────────────────────────────────────
import os
import json
import datetime
import re
import tempfile

# ──────────────────────────────────────────────────────
# GLOBAL VARIABLES & CONSTANTS (Variables / Data Types)
# ──────────────────────────────────────────────────────
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DATA_FILE = os.path.join(BASE_DIR, "students.json")
VALID_GENDERS = ["Male", "Female", "Other"]  # list of allowed values
MAX_MARKS = 100                      # int  – upper bound for marks
MIN_MARKS = 0                        # int  – lower bound for marks
PHONE_LENGTH = 10                    # int  – expected phone digit count


# ══════════════════════════════════════════════════════
#  OOP – Student class (Object-Oriented Programming)
# ══════════════════════════════════════════════════════
class Student:
    """Represents a single student record."""

    # Class variable (shared across all instances)
    total_students = 0

    def __init__(self, student_id: str, name: str, age: int,
                 gender: str, course: str, phone: str,
                 email: str, marks: float):
        # Instance variables
        self.student_id = student_id
        self.name = name
        self.age = age
        self.gender = gender
        self.course = course
        self.phone = phone
        self.email = email
        self.marks = marks
        self.grade = self._calculate_grade()   # derived attribute
        Student.total_students += 1            # update class counter

    # ── Private helper method ──────────────────────────
    def _calculate_grade(self) -> str:
        """Return letter grade based on marks (uses operators + conditionals)."""
        if self.marks >= 90:
            return "A+"
        elif self.marks >= 80:
            return "A"
        elif self.marks >= 70:
            return "B"
        elif self.marks >= 60:
            return "C"
        elif self.marks >= 50:
            return "D"
        else:
            return "F"

    # ── Convert to / from dictionary (Dictionaries concept) ──
    def to_dict(self) -> dict:
        """Serialize student to a dictionary."""
        return {
            "student_id": self.student_id,
            "name": self.name,
            "age": self.age,
            "gender": self.gender,
            "course": self.course,
            "phone": self.phone,
            "email": self.email,
            "marks": self.marks,
            "grade": self.grade,
        }

    @classmethod
    def from_dict(cls, data: dict) -> "Student":
        """Deserialize a student from a dictionary."""
        return cls(
            student_id=data["student_id"],
            name=data["name"],
            age=data["age"],
            gender=data["gender"],
            course=data["course"],
            phone=data["phone"],
            email=data["email"],
            marks=data["marks"],
        )

    # ── String representation ──────────────────────────
    def __str__(self) -> str:
        separator = "-" * 45
        return (
            f"\n{separator}\n"
            f"  Student ID   : {self.student_id}\n"
            f"  Name         : {self.name}\n"
            f"  Age          : {self.age}\n"
            f"  Gender       : {self.gender}\n"
            f"  Course       : {self.course}\n"
            f"  Phone        : {self.phone}\n"
            f"  Email        : {self.email}\n"
            f"  Marks        : {self.marks} / {MAX_MARKS}\n"
            f"  Grade        : {self.grade}\n"
            f"{separator}"
        )


# ══════════════════════════════════════════════════════
#  FILE HANDLING FUNCTIONS
# ══════════════════════════════════════════════════════
def load_students() -> list:
    """Load all student records from the JSON file."""
    if not os.path.exists(DATA_FILE):
        return []
    try:
        with open(DATA_FILE, "r", encoding="utf-8") as file:
            raw_data = json.load(file)
        if not isinstance(raw_data, list):
            raise ValueError("the top-level JSON value must be a list")
        students = []
        for index, record in enumerate(raw_data, start=1):
            if not isinstance(record, dict):
                raise ValueError(f"record {index} must be a JSON object")
            try:
                students.append(Student.from_dict(record))
            except (KeyError, TypeError, ValueError) as error:
                raise ValueError(f"record {index} is invalid: {error}") from error
    except (OSError, json.JSONDecodeError, ValueError) as error:
        raise RuntimeError(
            f"Could not load student data from '{DATA_FILE}': {error}"
        ) from error
    return students


def save_students(students: list) -> bool:
    """Atomically save all student records to the JSON file."""
    temporary_path = None
    try:
        records = [s.to_dict() for s in students]
        with tempfile.NamedTemporaryFile(
            mode="w",
            encoding="utf-8",
            dir=BASE_DIR,
            prefix=".students-",
            suffix=".tmp",
            delete=False,
        ) as file:
            temporary_path = file.name
            json.dump(records, file, indent=4)
        os.replace(temporary_path, DATA_FILE)
        return True
    except (OSError, TypeError) as e:
        print(f"  [Error] Could not save data: {e}")
        return False
    finally:
        if temporary_path and os.path.exists(temporary_path):
            try:
                os.remove(temporary_path)
            except OSError as error:
                print(f"  [Warning] Could not remove temporary file: {error}")


# ══════════════════════════════════════════════════════
#  VALIDATION FUNCTIONS (Functions concept)
# ══════════════════════════════════════════════════════
def is_unique_id(student_id: str, students: list) -> bool:
    """Check whether a student ID already exists."""
    for student in students:
        if student.student_id == student_id:
            return False
    return True


def validate_phone(phone: str) -> bool:
    """Validate phone number: must be exactly PHONE_LENGTH digits."""
    return phone.isdigit() and len(phone) == PHONE_LENGTH


def validate_marks(marks_str: str) -> bool:
    """Check that marks is a number within [MIN_MARKS, MAX_MARKS]."""
    try:
        value = float(marks_str)
        return MIN_MARKS <= value <= MAX_MARKS
    except ValueError:
        return False


def validate_age(age_str: str) -> bool:
    """Check that age is a positive integer between 5 and 100."""
    try:
        age = int(age_str)
        return 5 <= age <= 100
    except ValueError:
        return False


def validate_email(email: str) -> bool:
    """Check for a basic email address shape."""
    return re.fullmatch(r"[^@\s]+@[^@\s]+\.[^@\s]+", email) is not None


def validate_name(name: str) -> bool:
    """Allow alphabetic names with spaces, apostrophes, or hyphens."""
    return (
        bool(name)
        and any(character.isalpha() for character in name)
        and all(character.isalpha() or character in " '-" for character in name)
    )


# ══════════════════════════════════════════════════════
#  CORE CRUD FUNCTIONS
# ══════════════════════════════════════════════════════
def add_student(students: list) -> None:
    """Add a new student record."""
    print("\n" + "=" * 45)
    print("         ADD NEW STUDENT RECORD")
    print("=" * 45)

    while True:
        student_id = input("  Enter Student ID (e.g. STU001): ").strip().upper()
        if student_id == "":
            print("  [!] Student ID cannot be empty.")
        elif not is_unique_id(student_id, students):
            print(f"  [!] ID '{student_id}' already exists. Try another.")
        else:
            break

    while True:
        name = input("  Enter Student Name       : ").strip()
        if not validate_name(name):
            print("  [!] Enter a valid name using letters, spaces, apostrophes, or hyphens.")
        else:
            break

    while True:
        age_str = input("  Enter Age (5-100)        : ").strip()
        if validate_age(age_str):
            age = int(age_str)
            break
        print("  [!] Invalid age. Enter a number between 5 and 100.")

    while True:
        print(f"  Gender options: {', '.join(VALID_GENDERS)}")
        gender = input("  Enter Gender             : ").strip().title()
        if gender in VALID_GENDERS:
            break
        print(f"  [!] Choose from: {', '.join(VALID_GENDERS)}")

    while True:
        course = input("  Enter Course             : ").strip()
        if course == "":
            print("  [!] Course cannot be empty.")
        else:
            break

    while True:
        phone = input(f"  Enter Phone ({PHONE_LENGTH} digits) : ").strip()
        if validate_phone(phone):
            break
        print(f"  [!] Phone must be exactly {PHONE_LENGTH} digits.")

    while True:
        email = input("  Enter Email Address      : ").strip().lower()
        if validate_email(email):
            break
        print("  [!] Invalid email. Must contain '@' and '.'.")

    while True:
        marks_str = input(f"  Enter Marks (0-{MAX_MARKS})    : ").strip()
        if validate_marks(marks_str):
            marks = float(marks_str)
            break
        print(f"  [!] Marks must be between {MIN_MARKS} and {MAX_MARKS}.")

    new_student = Student(student_id, name, age, gender,
                          course, phone, email, marks)
    students.append(new_student)

    if save_students(students):
        print(f"\n  Student '{name}' added successfully!")
        print(f"  Grade assigned: {new_student.grade}")
    else:
        students.pop()
        print("  [!] Record could not be saved to file.")


def display_all_students(students: list) -> None:
    """Display all student records."""
    print("\n" + "=" * 45)
    print("         ALL STUDENT RECORDS")
    print("=" * 45)

    if len(students) == 0:
        print("  No records found. Add students first.")
        return

    for index, student in enumerate(students, start=1):
        print(f"\n  Record #{index}")
        print(student)

    print(f"\n  Total Records: {len(students)}")


def search_student(students: list) -> None:
    """Search student by ID or Name."""
    print("\n" + "=" * 45)
    print("         SEARCH STUDENT")
    print("=" * 45)

    if len(students) == 0:
        print("  No records available to search.")
        return

    print("  Search by:")
    print("  1. Student ID")
    print("  2. Student Name")
    choice = input("  Enter choice (1/2): ").strip()

    found = []

    if choice == "1":
        sid = input("  Enter Student ID to search: ").strip().upper()
        for student in students:
            if student.student_id == sid:
                found.append(student)

    elif choice == "2":
        keyword = input("  Enter Name (or part of name): ").strip().lower()
        for student in students:
            if keyword in student.name.lower():
                found.append(student)
    else:
        print("  [!] Invalid choice.")
        return

    if len(found) == 0:
        print("  No matching records found.")
    else:
        print(f"\n  Found {len(found)} result(s):")
        for student in found:
            print(student)


def update_student(students: list) -> None:
    """Update an existing student's details."""
    print("\n" + "=" * 45)
    print("         UPDATE STUDENT RECORD")
    print("=" * 45)

    if len(students) == 0:
        print("  No records available to update.")
        return

    sid = input("  Enter Student ID to update: ").strip().upper()
    target = None

    for student in students:
        if student.student_id == sid:
            target = student
            break

    if target is None:
        print(f"  [!] Student ID '{sid}' not found.")
        return

    print(f"\n  Current record:")
    print(target)

    print("\n  What would you like to update?")
    print("  1. Name       4. Course")
    print("  2. Age        5. Phone")
    print("  3. Gender     6. Email")
    print("  7. Marks      8. Cancel")

    field_choice = input("  Enter choice (1-8): ").strip()

    field_map = {
        "1": "name",
        "2": "age",
        "3": "gender",
        "4": "course",
        "5": "phone",
        "6": "email",
        "7": "marks",
    }

    if field_choice == "8":
        print("  Update cancelled.")
        return

    if field_choice not in field_map:
        print("  [!] Invalid choice.")
        return

    field = field_map[field_choice]
    previous_value = getattr(target, field)
    previous_grade = target.grade

    if field == "name":
        while True:
            new_val = input("  New Name: ").strip()
            if validate_name(new_val):
                target.name = new_val
                break
            print("  [!] Invalid name.")

    elif field == "age":
        while True:
            new_val = input("  New Age (5-100): ").strip()
            if validate_age(new_val):
                target.age = int(new_val)
                break
            print("  [!] Invalid age.")

    elif field == "gender":
        while True:
            new_val = input(f"  New Gender {VALID_GENDERS}: ").strip().title()
            if new_val in VALID_GENDERS:
                target.gender = new_val
                break
            print("  [!] Invalid gender.")

    elif field == "course":
        while True:
            new_val = input("  New Course: ").strip()
            if new_val:
                target.course = new_val
                break
            print("  [!] Course cannot be empty.")

    elif field == "phone":
        while True:
            new_val = input(f"  New Phone ({PHONE_LENGTH} digits): ").strip()
            if validate_phone(new_val):
                target.phone = new_val
                break
            print("  [!] Invalid phone number.")

    elif field == "email":
        while True:
            new_val = input("  New Email: ").strip().lower()
            if validate_email(new_val):
                target.email = new_val
                break
            print("  [!] Invalid email.")

    elif field == "marks":
        while True:
            new_val = input(f"  New Marks (0-{MAX_MARKS}): ").strip()
            if validate_marks(new_val):
                target.marks = float(new_val)
                target.grade = target._calculate_grade()
                break
            print("  [!] Invalid marks.")

    if save_students(students):
        print(f"\n  Record updated successfully!")
        print(target)
    else:
        setattr(target, field, previous_value)
        target.grade = previous_grade
        print("  [!] Could not save changes.")


def delete_student(students: list) -> None:
    """Delete a student record by Student ID."""
    print("\n" + "=" * 45)
    print("         DELETE STUDENT RECORD")
    print("=" * 45)

    if len(students) == 0:
        print("  No records available to delete.")
        return

    sid = input("  Enter Student ID to delete: ").strip().upper()
    target_index = -1

    for i in range(len(students)):
        if students[i].student_id == sid:
            target_index = i
            break

    if target_index == -1:
        print(f"  [!] Student ID '{sid}' not found.")
        return

    print("\n  Record to be deleted:")
    print(students[target_index])

    confirm = input("\n  Are you sure? (yes/no): ").strip().lower()
    if confirm == "yes":
        removed = students.pop(target_index)
        if save_students(students):
            print(f"\n  Student '{removed.name}' deleted successfully.")
        else:
            students.insert(target_index, removed)
            print("  [!] Could not save changes after deletion.")
    else:
        print("  Deletion cancelled.")


def show_statistics(students: list) -> None:
    """Display summary statistics."""
    print("\n" + "=" * 45)
    print("         STUDENT STATISTICS")
    print("=" * 45)

    total = len(students)

    if total == 0:
        print("  No records found.")
        return

    all_marks = [s.marks for s in students]
    highest = max(all_marks)
    lowest = min(all_marks)
    average = sum(all_marks) / total

    grade_count = {}
    for student in students:
        grade = student.grade
        if grade in grade_count:
            grade_count[grade] = grade_count[grade] + 1
        else:
            grade_count[grade] = 1

    gender_count = {}
    for student in students:
        g = student.gender
        gender_count[g] = gender_count.get(g, 0) + 1

    topper = students[0]
    for student in students:
        if student.marks > topper.marks:
            topper = student

    print(f"\n  Total Students : {total}")
    print(f"  Highest Marks  : {highest}")
    print(f"  Lowest Marks   : {lowest}")
    print(f"  Average Marks  : {average:.2f}")
    print(f"\n  Topper         : {topper.name} (ID: {topper.student_id})")
    print(f"  Topper Marks   : {topper.marks}  Grade: {topper.grade}")

    print("\n  Grade Distribution:")
    for grade, count in sorted(grade_count.items()):
        bar = "#" * count
        print(f"    {grade:>3} : {bar} ({count})")

    print("\n  Gender Distribution:")
    for gender, count in gender_count.items():
        print(f"    {gender:<8}: {count}")


def export_report(students: list) -> None:
    """Export all student records to a text report file."""
    print("\n" + "=" * 45)
    print("         EXPORT REPORT")
    print("=" * 45)

    if len(students) == 0:
        print("  No records to export.")
        return

    timestamp = datetime.datetime.now().strftime("%Y%m%d_%H%M%S")
    report_file = os.path.join(BASE_DIR, f"student_report_{timestamp}.txt")

    try:
        with open(report_file, "w", encoding="utf-8") as f:
            f.write("=" * 50 + "\n")
            f.write("       STUDENT MANAGEMENT SYSTEM REPORT\n")
            f.write(f"       Generated: {datetime.datetime.now()}\n")
            f.write("=" * 50 + "\n\n")

            for idx, student in enumerate(students, 1):
                f.write(f"Record #{idx}\n")
                for key, value in student.to_dict().items():
                    f.write(f"  {key.replace('_', ' ').title():<15}: {value}\n")
                f.write("\n")

            f.write(f"Total Students: {len(students)}\n")

        print(f"\n  Report exported to '{report_file}'")
    except IOError as e:
        print(f"  [Error] Could not write report: {e}")


# ══════════════════════════════════════════════════════
#  DISPLAY HELPERS
# ══════════════════════════════════════════════════════
def print_banner() -> None:
    """Print the application banner."""
    print("\n" + "=" * 45)
    print("      STUDENT MANAGEMENT SYSTEM")
    print("       Console-Based Application")
    print("=" * 45)


def print_menu() -> None:
    """Print the main menu."""
    print("\n" + "-" * 45)
    print("             MAIN MENU")
    print("-" * 45)
    print("  1. Add New Student")
    print("  2. Display All Students")
    print("  3. Search Student")
    print("  4. Update Student Record")
    print("  5. Delete Student Record")
    print("  6. View Statistics")
    print("  7. Export Report")
    print("  0. Exit")
    print("-" * 45)


# ══════════════════════════════════════════════════════
#  MAIN PROGRAM ENTRY POINT
# ══════════════════════════════════════════════════════
def main() -> None:
    """Main function – drives the menu loop."""
    print_banner()

    try:
        students = load_students()
    except RuntimeError as error:
        print(f"\n  [Error] {error}")
        return
    print(f"\n  Loaded {len(students)} existing record(s) from storage.")

    while True:
        print_menu()

        try:
            choice = input("  Enter your choice: ").strip()
        except (KeyboardInterrupt, EOFError):
            print("\n\n  Exiting... Goodbye!")
            break

        if choice == "1":
            add_student(students)
        elif choice == "2":
            display_all_students(students)
        elif choice == "3":
            search_student(students)
        elif choice == "4":
            update_student(students)
        elif choice == "5":
            delete_student(students)
        elif choice == "6":
            show_statistics(students)
        elif choice == "7":
            export_report(students)
        elif choice == "0":
            confirm = input("\n  Exit the system? (yes/no): ").strip().lower()
            if confirm == "yes":
                print("\n  Thank you for using the Student Management System.")
                print("  All records have been saved. Goodbye!\n")
                break
        else:
            print("  [!] Invalid choice. Please enter a number from 0 to 7.")


# ──────────────────────────────────────────────────────
# Run the program
# ──────────────────────────────────────────────────────
if __name__ == "__main__":
    main()