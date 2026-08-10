"""
student_manager.py
------------------
Handles validation and business logic for student data.
No database calls here — only pure Python validation.
"""

import re


# ─────────────────────────────────────────────────────────────
#  Constants
# ─────────────────────────────────────────────────────────────

REQUIRED_FIELDS = ["student_id", "first_name", "last_name", "course", "department"]

EMAIL_REGEX   = re.compile(r"^[\w.\-+]+@[\w\-]+\.[a-zA-Z]{2,}$")
PHONE_REGEX   = re.compile(r"^\+?[\d\s\-().]{7,15}$")
NAME_REGEX    = re.compile(r"^[A-Za-z][A-Za-z '\-]{0,49}$")
STUDENT_ID_REGEX = re.compile(r"^[A-Za-z0-9\-_]{1,20}$")


# ─────────────────────────────────────────────────────────────
#  Validation helpers
# ─────────────────────────────────────────────────────────────

def validate_student(data: dict, check_unique_id_fn=None, original_id: str = None) -> list:
    """Validate all student fields.

    Args:
        data              : dict of field values from the form.
        check_unique_id_fn: callable(student_id) → bool that returns True
                            if the ID already exists in the DB.
        original_id       : the old student_id when updating (to allow
                            keeping the same ID without false uniqueness error).

    Returns:
        A list of error message strings.  Empty list = no errors.
    """
    errors = []

    # ── Student ID ──────────────────────────────────────────
    sid = data.get("student_id", "").strip()
    if not sid:
        errors.append("Student ID is required.")
    elif not STUDENT_ID_REGEX.match(sid):
        errors.append("Student ID may only contain letters, digits, hyphens, or underscores (max 20 chars).")
    elif check_unique_id_fn is not None:
        # On update, allow the same ID (unchanged)
        is_existing = check_unique_id_fn(sid)
        if is_existing and sid != original_id:
            errors.append(f"Student ID '{sid}' is already taken. Please use a different ID.")

    # ── First Name ──────────────────────────────────────────
    fname = data.get("first_name", "").strip()
    if not fname:
        errors.append("First Name is required.")
    elif not NAME_REGEX.match(fname):
        errors.append("First Name must start with a letter and contain only letters, spaces, hyphens, or apostrophes.")

    # ── Last Name ───────────────────────────────────────────
    lname = data.get("last_name", "").strip()
    if not lname:
        errors.append("Last Name is required.")
    elif not NAME_REGEX.match(lname):
        errors.append("Last Name must start with a letter and contain only letters, spaces, hyphens, or apostrophes.")

    # ── Email (optional, but validated when provided) ───────
    email = data.get("email", "").strip()
    if email and not EMAIL_REGEX.match(email):
        errors.append("Email address format is invalid. Example: student@example.com")

    # ── Phone (optional, but validated when provided) ───────
    phone = data.get("phone", "").strip()
    if phone and not PHONE_REGEX.match(phone):
        errors.append("Phone number is invalid. Use digits, spaces, '+', '-', or parentheses (7-15 chars).")

    # ── Course ───────────────────────────────────────────────
    course = data.get("course", "").strip()
    if not course:
        errors.append("Course is required.")

    # ── Department ───────────────────────────────────────────
    dept = data.get("department", "").strip()
    if not dept:
        errors.append("Department is required.")

    return errors


def sanitize_data(data: dict) -> dict:
    """Return a copy of data with all string values stripped of whitespace."""
    return {k: (v.strip() if isinstance(v, str) else v) for k, v in data.items()}
