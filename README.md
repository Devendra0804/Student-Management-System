# Student Management System

## Description

A desktop-based **Student Management System** developed using **Python**, **Tkinter**, and **SQLite3**.  
No web server, no external packages, no internet connection required.

---

## Technologies Used

| Technology | Purpose                     |
|------------|-----------------------------|
| Python 3   | Core programming language   |
| Tkinter    | Desktop GUI                 |
| SQLite3    | Local database (built-in)   |

---

## Features

- **Add Student** – Save a new student with full validation
- **View Students** – Display all students in a sortable table
- **Update Student** – Select a row, edit fields, and save changes
- **Delete Student** – Remove a student with a confirmation dialog
- **Search** – Find students by ID, name, course, or department
- **Show All** – Reset search and display every record
- **Clear Form** – Reset all input fields instantly
- **Student Count** – Live total shown above the table
- **Status Bar** – Feedback messages at the bottom of the window
- **Sample Data** – 5 students pre-loaded on first launch
- **Keyboard Shortcuts** – Speed up common actions

---

## Project Structure

```
Student Management System/
├── main.py            ← Tkinter GUI & app entry point
├── database.py        ← SQLite CRUD & search operations
├── student_manager.py ← Validation & business logic
├── students.db        ← Auto-created SQLite database file
├── README.md          ← This file
└── requirements.txt   ← (empty – no external packages needed)
```

---

## How to Run

### Prerequisites

- **Python 3.8 or higher** installed on your system.  
  Download from [https://www.python.org/downloads/](https://www.python.org/downloads/)

> Tkinter and SQLite3 are included with Python — no `pip install` required.

### Start the Application

Open a terminal in the project folder and run:

```bash
python main.py
```

The application window opens automatically.  
The database file `students.db` is created automatically on first launch.

---

## Keyboard Shortcuts

| Shortcut | Action          |
|----------|-----------------|
| Ctrl+A   | Add Student     |
| Ctrl+U   | Update Student  |
| Ctrl+D   | Delete Student  |
| Ctrl+F   | Search          |
| Ctrl+L   | Clear Form      |

---

## Student Fields

| Field       | Required | Notes                          |
|-------------|----------|--------------------------------|
| Student ID  | ✅ Yes   | Must be unique                 |
| First Name  | ✅ Yes   | Letters only                   |
| Last Name   | ✅ Yes   | Letters only                   |
| Gender      | –        | Dropdown: Male / Female / Other|
| Date of Birth | –      | Format: YYYY-MM-DD             |
| Email       | –        | Validated if provided          |
| Phone       | –        | Validated if provided          |
| Address     | –        | Free text                      |
| Course      | ✅ Yes   |                                |
| Year        | –        | Dropdown: 1st – 5th            |
| Department  | ✅ Yes   |                                |

---

## Sample Students (Pre-loaded)

| ID   | Name          | Department             |
|------|---------------|------------------------|
| 1001 | Rahul Sharma  | Computer Engineering   |
| 1002 | Priya Patil   | Information Technology |
| 1003 | Amit Singh    | Computer Engineering   |
| 1004 | Sneha Joshi   | Electronics            |
| 1005 | Rohit More    | Information Technology |

---

## Notes

- Data is stored **permanently** in `students.db` (SQLite).
- Sample data is inserted **only once** when the database is empty.
- No internet connection, login, or web server is needed.
- The application is designed for **beginner-friendly college projects**.

---

## License

Free to use for educational purposes.
