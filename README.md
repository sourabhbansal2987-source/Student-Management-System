# Student Management System

A menu-driven, command-line application for managing student records. Records are stored locally in a JSON file, and reports can be exported as text files.

## Features

- Add, list, search, update, and delete student records
- Validate student details, including age, phone number, email, and marks
- Automatically calculate grades from marks
- View class statistics, grade distribution, and top scorer
- Export student records to a timestamped text report
- Persist data between runs using `students.json`

## Requirements

- Python 3.8 or later
- No third-party packages required

## Run

Clone or download this repository, then run:

```bash
python student_management_system.py
```

On Windows, you can also use:

```powershell
py student_management_system.py
```

## Menu

| Option | Action |
| --- | --- |
| 1 | Add a student |
| 2 | Display all students |
| 3 | Search by student ID or name |
| 4 | Update a student's details |
| 5 | Delete a student |
| 6 | View student statistics |
| 7 | Export a text report |
| 0 | Exit |

Student IDs must be unique. Phone numbers must contain 10 digits, ages must be from 5 to 100, and marks must be between 0 and 100.

## Data and privacy

The application creates `students.json` and exported `student_report_*.txt` files beside the Python script. These files can contain personal information; keep them private and do not commit real student data to a public repository. The app does not upload data to a server.

If the JSON data file is malformed or cannot be read, the program reports the problem and exits without replacing the existing file.

## Project structure

```text
.
├── student_management_system.py
├── README.md
└── .gitignore
```
