"""
database.py
-----------
Handles all SQLite database operations for the Student Management System.
Responsible for:
  - Database connection
  - Table creation
  - INSERT / SELECT / UPDATE / DELETE / SEARCH
"""

import sqlite3
import os


# Path to the database file (created next to this script)
DB_PATH = os.path.join(os.path.dirname(os.path.abspath(__file__)), "students.db")


def get_connection():
    """Return a new SQLite connection with row_factory set."""
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn


def initialize_database():
    """Create the students table if it does not already exist."""
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS students (
            id          INTEGER PRIMARY KEY AUTOINCREMENT,
            student_id  TEXT    UNIQUE NOT NULL,
            first_name  TEXT    NOT NULL,
            last_name   TEXT    NOT NULL,
            gender      TEXT    NOT NULL,
            dob         TEXT,
            email       TEXT,
            phone       TEXT,
            address     TEXT,
            course      TEXT    NOT NULL,
            year        TEXT,
            department  TEXT    NOT NULL
        )
    """)
    conn.commit()
    conn.close()


# ─────────────────────────────────────────────────────────────
#  CRUD
# ─────────────────────────────────────────────────────────────

def add_student(data: dict) -> None:
    """Insert a new student record.

    Args:
        data: dict with keys matching every column (except id).
    Raises:
        sqlite3.IntegrityError if student_id is not unique.
    """
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("""
        INSERT INTO students
            (student_id, first_name, last_name, gender, dob,
             email, phone, address, course, year, department)
        VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
    """, (
        data["student_id"],
        data["first_name"],
        data["last_name"],
        data["gender"],
        data["dob"],
        data["email"],
        data["phone"],
        data["address"],
        data["course"],
        data["year"],
        data["department"],
    ))
    conn.commit()
    conn.close()


def get_all_students() -> list:
    """Return all student rows as a list of dicts."""
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM students ORDER BY id ASC")
    rows = [dict(row) for row in cursor.fetchall()]
    conn.close()
    return rows


def get_student_by_student_id(student_id: str) -> dict | None:
    """Return a single student dict or None if not found."""
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM students WHERE student_id = ?", (student_id,))
    row = cursor.fetchone()
    conn.close()
    return dict(row) if row else None


def update_student(student_id: str, data: dict) -> None:
    """Update all fields for the given student_id.

    Args:
        student_id: the original student_id used to locate the record.
        data: dict with updated values (student_id may change too).
    """
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("""
        UPDATE students
        SET student_id = ?,
            first_name = ?,
            last_name  = ?,
            gender     = ?,
            dob        = ?,
            email      = ?,
            phone      = ?,
            address    = ?,
            course     = ?,
            year       = ?,
            department = ?
        WHERE student_id = ?
    """, (
        data["student_id"],
        data["first_name"],
        data["last_name"],
        data["gender"],
        data["dob"],
        data["email"],
        data["phone"],
        data["address"],
        data["course"],
        data["year"],
        data["department"],
        student_id,          # WHERE clause — original ID
    ))
    conn.commit()
    conn.close()


def delete_student(student_id: str) -> None:
    """Delete a student by student_id."""
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("DELETE FROM students WHERE student_id = ?", (student_id,))
    conn.commit()
    conn.close()


def search_students(query: str) -> list:
    """Return students whose ID, first name, last name, course, or department
    contains *query* (case-insensitive).
    """
    pattern = f"%{query}%"
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("""
        SELECT * FROM students
        WHERE  student_id  LIKE ?
            OR first_name  LIKE ?
            OR last_name   LIKE ?
            OR course      LIKE ?
            OR department  LIKE ?
        ORDER BY id ASC
    """, (pattern, pattern, pattern, pattern, pattern))
    rows = [dict(row) for row in cursor.fetchall()]
    conn.close()
    return rows


def count_students() -> int:
    """Return the total number of students in the database."""
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT COUNT(*) FROM students")
    total = cursor.fetchone()[0]
    conn.close()
    return total


def student_id_exists(student_id: str) -> bool:
    """Return True if the given student_id already exists."""
    return get_student_by_student_id(student_id) is not None


# ─────────────────────────────────────────────────────────────
#  Sample Data (inserted only once on first run)
# ─────────────────────────────────────────────────────────────

SAMPLE_STUDENTS = [
    {
        "student_id": "1001",
        "first_name": "Rahul",
        "last_name":  "Sharma",
        "gender":     "Male",
        "dob":        "2002-06-15",
        "email":      "rahul.sharma@example.com",
        "phone":      "9876543210",
        "address":    "12, MG Road, Pune",
        "course":     "B.Tech",
        "year":       "3rd",
        "department": "Computer Engineering",
    },
    {
        "student_id": "1002",
        "first_name": "Priya",
        "last_name":  "Patil",
        "gender":     "Female",
        "dob":        "2003-02-28",
        "email":      "priya.patil@example.com",
        "phone":      "9823456781",
        "address":    "45, FC Road, Nashik",
        "course":     "B.Tech",
        "year":       "2nd",
        "department": "Information Technology",
    },
    {
        "student_id": "1003",
        "first_name": "Amit",
        "last_name":  "Singh",
        "gender":     "Male",
        "dob":        "2001-11-10",
        "email":      "amit.singh@example.com",
        "phone":      "9112233445",
        "address":    "78, Tilak Nagar, Mumbai",
        "course":     "B.Tech",
        "year":       "4th",
        "department": "Computer Engineering",
    },
    {
        "student_id": "1004",
        "first_name": "Sneha",
        "last_name":  "Joshi",
        "gender":     "Female",
        "dob":        "2003-07-20",
        "email":      "sneha.joshi@example.com",
        "phone":      "9988776655",
        "address":    "33, Koregaon Park, Pune",
        "course":     "B.E.",
        "year":       "2nd",
        "department": "Electronics",
    },
    {
        "student_id": "1005",
        "first_name": "Rohit",
        "last_name":  "More",
        "gender":     "Male",
        "dob":        "2002-04-05",
        "email":      "rohit.more@example.com",
        "phone":      "9765432109",
        "address":    "21, Peth Road, Kolhapur",
        "course":     "B.Tech",
        "year":       "3rd",
        "department": "Information Technology",
    },
]


def insert_sample_data() -> None:
    """Insert sample students only if the table is currently empty."""
    if count_students() == 0:
        for student in SAMPLE_STUDENTS:
            try:
                add_student(student)
            except sqlite3.IntegrityError:
                pass  # Skip if somehow already present
