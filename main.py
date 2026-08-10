"""
main.py
-------
Student Management System – Tkinter GUI
Run this file to start the application:
    python main.py
"""

import tkinter as tk
from tkinter import ttk, messagebox
import sqlite3

import database as db
import student_manager as sm


# ═══════════════════════════════════════════════════════════════════════════════
#  Colour Palette & Style Constants
# ═══════════════════════════════════════════════════════════════════════════════

BG_MAIN       = "#F0F4F8"   # light grey-blue background
BG_HEADER     = "#1A2940"   # dark navy header
BG_SECTION    = "#FFFFFF"   # white card panels
BG_TABLE      = "#FFFFFF"
BG_BUTTON_ADD = "#2ECC71"   # green
BG_BUTTON_UPD = "#3498DB"   # blue
BG_BUTTON_DEL = "#E74C3C"   # red
BG_BUTTON_CLR = "#95A5A6"   # grey
BG_BUTTON_SCH = "#9B59B6"   # purple
BG_BUTTON_ALL = "#1ABC9C"   # teal
FG_WHITE      = "#FFFFFF"
FG_DARK       = "#1A2940"
FG_MUTED      = "#7F8C8D"
FG_HEADER     = "#ECF0F1"
ACCENT        = "#3498DB"

FONT_TITLE    = ("Segoe UI", 18, "bold")
FONT_SUBTITLE = ("Segoe UI", 10)
FONT_SECTION  = ("Segoe UI", 11, "bold")
FONT_LABEL    = ("Segoe UI", 10)
FONT_ENTRY    = ("Segoe UI", 10)
FONT_BTN      = ("Segoe UI", 10, "bold")
FONT_STATUS   = ("Segoe UI", 9)
FONT_COUNT    = ("Segoe UI", 10, "bold")
FONT_TABLE    = ("Segoe UI", 10)


# ═══════════════════════════════════════════════════════════════════════════════
#  Main Application
# ═══════════════════════════════════════════════════════════════════════════════

class StudentManagementApp(tk.Tk):
    """Root window – holds all frames and orchestrates the UI."""

    def __init__(self):
        super().__init__()

        # ── Window setup ────────────────────────────────────────
        self.title("Student Management System")
        self.geometry("1280x780")
        self.minsize(1100, 700)
        self.configure(bg=BG_MAIN)
        self.resizable(True, True)

        # Centre window on screen
        self.update_idletasks()
        w = self.winfo_screenwidth()
        h = self.winfo_screenheight()
        x = (w - 1280) // 2
        y = (h - 780)  // 2
        self.geometry(f"1280x780+{x}+{y}")

        # ── State ────────────────────────────────────────────────
        self._selected_student_id: str | None = None  # original ID when editing

        # ── StringVars for form fields ───────────────────────────
        self.var_student_id  = tk.StringVar()
        self.var_first_name  = tk.StringVar()
        self.var_last_name   = tk.StringVar()
        self.var_gender      = tk.StringVar(value="Male")
        self.var_dob         = tk.StringVar()
        self.var_email       = tk.StringVar()
        self.var_phone       = tk.StringVar()
        self.var_address     = tk.StringVar()
        self.var_course      = tk.StringVar()
        self.var_year        = tk.StringVar(value="1st")
        self.var_department  = tk.StringVar()
        self.var_search      = tk.StringVar()
        self.var_status      = tk.StringVar(value="Ready")
        self.var_count       = tk.StringVar(value="Total Students: 0")

        # ── Build UI ─────────────────────────────────────────────
        self._build_styles()
        self._build_header()
        self._build_body()
        self._build_status_bar()

        # ── Keyboard shortcuts ───────────────────────────────────
        self.bind("<Control-a>", lambda e: self._add_student())
        self.bind("<Control-A>", lambda e: self._add_student())
        self.bind("<Control-u>", lambda e: self._update_student())
        self.bind("<Control-U>", lambda e: self._update_student())
        self.bind("<Control-d>", lambda e: self._delete_student())
        self.bind("<Control-D>", lambda e: self._delete_student())
        self.bind("<Control-f>", lambda e: self._search_students())
        self.bind("<Control-F>", lambda e: self._search_students())
        self.bind("<Control-l>", lambda e: self._clear_form())
        self.bind("<Control-L>", lambda e: self._clear_form())

        # ── Database + initial load ──────────────────────────────
        db.initialize_database()
        db.insert_sample_data()
        self._load_table()
        self._update_count()

    # ─────────────────────────────────────────────────────────
    #  ttk Style
    # ─────────────────────────────────────────────────────────

    def _build_styles(self):
        style = ttk.Style(self)
        style.theme_use("clam")

        # Treeview
        style.configure("Treeview",
                         background=BG_TABLE,
                         foreground=FG_DARK,
                         rowheight=28,
                         fieldbackground=BG_TABLE,
                         font=FONT_TABLE)
        style.configure("Treeview.Heading",
                         background=BG_HEADER,
                         foreground=FG_WHITE,
                         font=("Segoe UI", 10, "bold"),
                         relief="flat")
        style.map("Treeview",
                  background=[("selected", ACCENT)],
                  foreground=[("selected", FG_WHITE)])
        style.map("Treeview.Heading",
                  background=[("active", "#2C3E50")])

        # Vertical scrollbar
        style.configure("Vertical.TScrollbar",
                         background=BG_MAIN,
                         troughcolor=BG_MAIN,
                         arrowcolor=FG_DARK)

        # Combobox
        style.configure("TCombobox",
                         fieldbackground="white",
                         background="white",
                         foreground=FG_DARK)

    # ─────────────────────────────────────────────────────────
    #  Header
    # ─────────────────────────────────────────────────────────

    def _build_header(self):
        header = tk.Frame(self, bg=BG_HEADER, pady=16)
        header.pack(fill="x", side="top")

        tk.Label(header,
                 text="🎓  STUDENT MANAGEMENT SYSTEM",
                 bg=BG_HEADER, fg=FG_HEADER,
                 font=FONT_TITLE).pack()

        tk.Label(header,
                 text="Student Record Management Application",
                 bg=BG_HEADER, fg="#AAB8C2",
                 font=FONT_SUBTITLE).pack(pady=(2, 0))

    # ─────────────────────────────────────────────────────────
    #  Body (left form + right table)
    # ─────────────────────────────────────────────────────────

    def _build_body(self):
        body = tk.Frame(self, bg=BG_MAIN)
        body.pack(fill="both", expand=True, padx=12, pady=10)

        # Left panel
        left = tk.Frame(body, bg=BG_MAIN, width=420)
        left.pack(side="left", fill="y", padx=(0, 8))
        left.pack_propagate(False)

        # Right panel
        right = tk.Frame(body, bg=BG_MAIN)
        right.pack(side="right", fill="both", expand=True)

        self._build_form(left)
        self._build_buttons(left)
        self._build_search(right)
        self._build_table(right)

    # ─────────────────────────────────────────────────────────
    #  Student Form
    # ─────────────────────────────────────────────────────────

    def _build_form(self, parent):
        card = self._card(parent, "📋  Student Information")
        card.pack(fill="x", pady=(0, 8))

        inner = tk.Frame(card, bg=BG_SECTION)
        inner.pack(fill="x", padx=16, pady=(0, 12))

        fields = [
            ("Student ID *",  "entry",    self.var_student_id),
            ("First Name *",  "entry",    self.var_first_name),
            ("Last Name *",   "entry",    self.var_last_name),
            ("Gender",        "combo",    self.var_gender,
             ["Male", "Female", "Other"]),
            ("Date of Birth", "entry",    self.var_dob,
             None, "YYYY-MM-DD"),
            ("Email",         "entry",    self.var_email),
            ("Phone",         "entry",    self.var_phone),
            ("Address",       "entry",    self.var_address),
            ("Course *",      "entry",    self.var_course),
            ("Year",          "combo",    self.var_year,
             ["1st", "2nd", "3rd", "4th", "5th"]),
            ("Department *",  "entry",    self.var_department),
        ]

        for row_idx, field in enumerate(fields):
            label_text = field[0]
            widget_type = field[1]
            var = field[2]
            options = field[3] if len(field) > 3 else None
            placeholder = field[4] if len(field) > 4 else ""

            # Label
            tk.Label(inner, text=label_text, bg=BG_SECTION,
                     fg=FG_DARK, font=FONT_LABEL,
                     anchor="w").grid(row=row_idx, column=0,
                                      sticky="w", pady=4, padx=(0, 10))

            # Widget
            if widget_type == "combo":
                w = ttk.Combobox(inner, textvariable=var,
                                 values=options, state="readonly",
                                 font=FONT_ENTRY, width=24)
            else:
                w = tk.Entry(inner, textvariable=var,
                             font=FONT_ENTRY, width=26,
                             bg="white", fg=FG_DARK,
                             relief="solid", bd=1,
                             insertbackground=FG_DARK)

            w.grid(row=row_idx, column=1, sticky="ew", pady=4)

            # Placeholder hint (shown as tooltip-style label)
            if placeholder:
                tk.Label(inner, text=placeholder,
                         bg=BG_SECTION, fg=FG_MUTED,
                         font=("Segoe UI", 8)).grid(
                             row=row_idx, column=2,
                             sticky="w", padx=(4, 0))

        inner.columnconfigure(1, weight=1)

    # ─────────────────────────────────────────────────────────
    #  Action Buttons
    # ─────────────────────────────────────────────────────────

    def _build_buttons(self, parent):
        card = self._card(parent, "⚡  Actions")
        card.pack(fill="x", pady=(0, 8))

        btn_frame = tk.Frame(card, bg=BG_SECTION)
        btn_frame.pack(fill="x", padx=16, pady=(0, 14))

        buttons = [
            ("➕  Add Student\n(Ctrl+A)",  BG_BUTTON_ADD, self._add_student),
            ("✏️  Update\n(Ctrl+U)",       BG_BUTTON_UPD, self._update_student),
            ("🗑  Delete\n(Ctrl+D)",        BG_BUTTON_DEL, self._delete_student),
            ("🔄  Clear\n(Ctrl+L)",         BG_BUTTON_CLR, self._clear_form),
        ]

        btn_frame.columnconfigure((0, 1, 2, 3), weight=1)
        for col, (text, bg, cmd) in enumerate(buttons):
            tk.Button(btn_frame, text=text, bg=bg,
                      fg=FG_WHITE, font=FONT_BTN,
                      relief="flat", cursor="hand2",
                      activebackground=bg,
                      activeforeground=FG_WHITE,
                      pady=8, command=cmd).grid(
                          row=0, column=col,
                          sticky="ew", padx=3, pady=4)

    # ─────────────────────────────────────────────────────────
    #  Search Bar
    # ─────────────────────────────────────────────────────────

    def _build_search(self, parent):
        card = self._card(parent, "🔍  Search Students")
        card.pack(fill="x", pady=(0, 8))

        inner = tk.Frame(card, bg=BG_SECTION)
        inner.pack(fill="x", padx=16, pady=(0, 12))

        # Search entry
        self.entry_search = tk.Entry(
            inner, textvariable=self.var_search,
            font=FONT_ENTRY, bg="white", fg=FG_DARK,
            relief="solid", bd=1,
            insertbackground=FG_DARK)
        self.entry_search.pack(side="left", fill="x",
                                expand=True, ipady=6, padx=(0, 8))
        # Press Enter to search
        self.entry_search.bind("<Return>", lambda e: self._search_students())

        tk.Button(inner, text="🔍 Search",
                  bg=BG_BUTTON_SCH, fg=FG_WHITE,
                  font=FONT_BTN, relief="flat",
                  cursor="hand2", padx=10,
                  activebackground=BG_BUTTON_SCH,
                  command=self._search_students).pack(side="left", padx=(0, 4))

        tk.Button(inner, text="📋 Show All",
                  bg=BG_BUTTON_ALL, fg=FG_WHITE,
                  font=FONT_BTN, relief="flat",
                  cursor="hand2", padx=10,
                  activebackground=BG_BUTTON_ALL,
                  command=self._show_all).pack(side="left")

    # ─────────────────────────────────────────────────────────
    #  Student Table (Treeview)
    # ─────────────────────────────────────────────────────────

    def _build_table(self, parent):
        card = self._card(parent, "📊  Student Records")
        card.pack(fill="both", expand=True)

        # Count label in the same "header" row
        self._count_label = tk.Label(
            card, textvariable=self.var_count,
            bg=BG_SECTION, fg=ACCENT, font=FONT_COUNT)
        self._count_label.place(relx=1.0, y=12, anchor="ne", x=-16)

        table_frame = tk.Frame(card, bg=BG_SECTION)
        table_frame.pack(fill="both", expand=True, padx=12, pady=(0, 12))

        columns = (
            "student_id", "first_name", "last_name",
            "gender", "dob", "email", "phone",
            "course", "year", "department"
        )
        col_headers = (
            "Student ID", "First Name", "Last Name",
            "Gender", "DOB", "Email", "Phone",
            "Course", "Year", "Department"
        )
        col_widths = (90, 100, 100, 70, 100, 160, 110, 100, 50, 140)

        self.tree = ttk.Treeview(
            table_frame, columns=columns,
            show="headings", selectmode="browse")

        for col, header, width in zip(columns, col_headers, col_widths):
            self.tree.heading(col, text=header,
                              command=lambda c=col: self._sort_column(c))
            self.tree.column(col, width=width, minwidth=60, anchor="center")

        # Alternating row colours
        self.tree.tag_configure("odd",  background="#F7F9FC")
        self.tree.tag_configure("even", background="#FFFFFF")

        # Scrollbars
        vsb = ttk.Scrollbar(table_frame, orient="vertical",
                             command=self.tree.yview)
        hsb = ttk.Scrollbar(table_frame, orient="horizontal",
                             command=self.tree.xview)
        self.tree.configure(yscrollcommand=vsb.set,
                            xscrollcommand=hsb.set)

        self.tree.grid(row=0, column=0, sticky="nsew")
        vsb.grid(row=0, column=1, sticky="ns")
        hsb.grid(row=1, column=0, sticky="ew")
        table_frame.rowconfigure(0, weight=1)
        table_frame.columnconfigure(0, weight=1)

        # Click = populate form
        self.tree.bind("<<TreeviewSelect>>", self._on_tree_select)

    # ─────────────────────────────────────────────────────────
    #  Status Bar
    # ─────────────────────────────────────────────────────────

    def _build_status_bar(self):
        bar = tk.Frame(self, bg=BG_HEADER, pady=5)
        bar.pack(fill="x", side="bottom")
        tk.Label(bar, textvariable=self.var_status,
                 bg=BG_HEADER, fg="#AAB8C2",
                 font=FONT_STATUS, anchor="w",
                 padx=12).pack(side="left")

    # ─────────────────────────────────────────────────────────
    #  Helpers
    # ─────────────────────────────────────────────────────────

    def _card(self, parent, title: str) -> tk.Frame:
        """Create a white rounded card with a coloured title label."""
        frame = tk.Frame(parent, bg=BG_SECTION,
                         relief="flat", bd=0,
                         highlightbackground="#D5DDE5",
                         highlightthickness=1)
        tk.Label(frame, text=title, bg=BG_SECTION,
                 fg=FG_DARK, font=FONT_SECTION,
                 anchor="w", padx=16, pady=10).pack(fill="x")
        ttk.Separator(frame, orient="horizontal").pack(fill="x")
        return frame

    def _set_status(self, msg: str, colour: str = "#AAB8C2"):
        self.var_status.set(msg)

    def _update_count(self):
        total = db.count_students()
        self.var_count.set(f"Total Students: {total}")

    def _collect_form_data(self) -> dict:
        return {
            "student_id": self.var_student_id.get(),
            "first_name": self.var_first_name.get(),
            "last_name":  self.var_last_name.get(),
            "gender":     self.var_gender.get(),
            "dob":        self.var_dob.get(),
            "email":      self.var_email.get(),
            "phone":      self.var_phone.get(),
            "address":    self.var_address.get(),
            "course":     self.var_course.get(),
            "year":       self.var_year.get(),
            "department": self.var_department.get(),
        }

    def _populate_form(self, student: dict):
        """Fill form fields from a student dict."""
        self.var_student_id.set(student.get("student_id", ""))
        self.var_first_name.set(student.get("first_name", ""))
        self.var_last_name.set(student.get("last_name",  ""))
        self.var_gender.set(student.get("gender",     "Male"))
        self.var_dob.set(student.get("dob",         ""))
        self.var_email.set(student.get("email",       ""))
        self.var_phone.set(student.get("phone",       ""))
        self.var_address.set(student.get("address",     ""))
        self.var_course.set(student.get("course",      ""))
        self.var_year.set(student.get("year",        "1st"))
        self.var_department.set(student.get("department", ""))

    def _clear_form(self):
        self.var_student_id.set("")
        self.var_first_name.set("")
        self.var_last_name.set("")
        self.var_gender.set("Male")
        self.var_dob.set("")
        self.var_email.set("")
        self.var_phone.set("")
        self.var_address.set("")
        self.var_course.set("")
        self.var_year.set("1st")
        self.var_department.set("")
        self._selected_student_id = None
        self._set_status("Form cleared.")
        # Deselect table row
        for item in self.tree.selection():
            self.tree.selection_remove(item)

    # ─────────────────────────────────────────────────────────
    #  Table Operations
    # ─────────────────────────────────────────────────────────

    def _load_table(self, rows: list | None = None):
        """Reload the treeview. Passes a custom row list for search results."""
        for item in self.tree.get_children():
            self.tree.delete(item)

        students = rows if rows is not None else db.get_all_students()
        for idx, s in enumerate(students):
            tag = "odd" if idx % 2 == 0 else "even"
            self.tree.insert("", "end", iid=s["student_id"],
                             values=(
                                 s["student_id"],
                                 s["first_name"],
                                 s["last_name"],
                                 s["gender"],
                                 s["dob"],
                                 s["email"],
                                 s["phone"],
                                 s["course"],
                                 s["year"],
                                 s["department"],
                             ), tags=(tag,))

    def _on_tree_select(self, event):
        """When a row is clicked, populate the form."""
        selection = self.tree.selection()
        if not selection:
            return
        student_id = selection[0]   # iid == student_id
        student = db.get_student_by_student_id(student_id)
        if student:
            self._populate_form(student)
            self._selected_student_id = student_id
            self._set_status(f"Selected: {student['first_name']} {student['last_name']}")

    def _sort_column(self, col: str):
        """Sort the table by the clicked column header (toggle asc/desc)."""
        items = [(self.tree.set(k, col), k) for k in self.tree.get_children("")]
        items.sort(reverse=getattr(self, "_sort_reverse", False))
        for index, (_, k) in enumerate(items):
            self.tree.move(k, "", index)
        self._sort_reverse = not getattr(self, "_sort_reverse", False)

    # ─────────────────────────────────────────────────────────
    #  CRUD Handlers
    # ─────────────────────────────────────────────────────────

    def _add_student(self):
        data = sm.sanitize_data(self._collect_form_data())
        errors = sm.validate_student(
            data,
            check_unique_id_fn=db.student_id_exists,
            original_id=None,   # Adding new → any existing ID is a duplicate
        )
        if errors:
            messagebox.showerror("Validation Error",
                                 "\n• ".join(["Please fix the following:"] + errors),
                                 parent=self)
            return

        try:
            db.add_student(data)
        except Exception as exc:
            # Catch any remaining DB errors (e.g., race-condition duplicate)
            if "UNIQUE" in str(exc).upper():
                messagebox.showerror(
                    "Duplicate ID",
                    f"Student ID '{data['student_id']}' already exists.",
                    parent=self)
            else:
                messagebox.showerror("Database Error", str(exc), parent=self)
            return

        self._load_table()
        self._update_count()
        self._clear_form()
        self._set_status(f"✅ Student '{data['first_name']} {data['last_name']}' added successfully.")
        messagebox.showinfo("Success", "Student added successfully.", parent=self)

    def _update_student(self):
        if not self._selected_student_id:
            messagebox.showwarning(
                "No Selection",
                "Please select a student from the table first.",
                parent=self)
            return

        data = sm.sanitize_data(self._collect_form_data())
        errors = sm.validate_student(
            data,
            check_unique_id_fn=db.student_id_exists,
            original_id=self._selected_student_id,
        )
        if errors:
            messagebox.showerror("Validation Error",
                                 "\n• ".join(["Please fix the following:"] + errors),
                                 parent=self)
            return

        try:
            db.update_student(self._selected_student_id, data)
        except Exception as exc:
            messagebox.showerror("Database Error", str(exc), parent=self)
            return

        self._selected_student_id = data["student_id"]  # ID may have changed
        self._load_table()
        self._update_count()
        self._set_status(f"✏️ Student '{data['first_name']} {data['last_name']}' updated successfully.")
        messagebox.showinfo("Success", "Student information updated successfully.", parent=self)

    def _delete_student(self):
        if not self._selected_student_id:
            messagebox.showwarning(
                "No Selection",
                "Please select a student from the table first.",
                parent=self)
            return

        student = db.get_student_by_student_id(self._selected_student_id)
        name = f"{student['first_name']} {student['last_name']}" if student else self._selected_student_id

        confirm = messagebox.askyesno(
            "Confirm Deletion",
            f"Are you sure you want to delete the record of:\n\n"
            f"  {name}  (ID: {self._selected_student_id})?\n\n"
            "This action cannot be undone.",
            parent=self)
        if not confirm:
            self._set_status("Deletion cancelled.")
            return

        try:
            db.delete_student(self._selected_student_id)
        except Exception as exc:
            messagebox.showerror("Database Error", str(exc), parent=self)
            return

        self._load_table()
        self._update_count()
        self._clear_form()
        self._set_status(f"🗑 Student '{name}' deleted successfully.")
        messagebox.showinfo("Deleted", f"Student '{name}' has been deleted.", parent=self)

    # ─────────────────────────────────────────────────────────
    #  Search
    # ─────────────────────────────────────────────────────────

    def _search_students(self):
        query = self.var_search.get().strip()
        if not query:
            messagebox.showinfo("Search", "Please enter a search term.", parent=self)
            return
        results = db.search_students(query)
        self._load_table(results)
        count = len(results)
        self._set_status(f"🔍 Found {count} student(s) matching '{query}'.")
        if count == 0:
            messagebox.showinfo("No Results",
                                f"No students found matching '{query}'.",
                                parent=self)

    def _show_all(self):
        self.var_search.set("")
        self._load_table()
        self._set_status("Showing all students.")


# ═══════════════════════════════════════════════════════════════════════════════
#  Entry Point
# ═══════════════════════════════════════════════════════════════════════════════

if __name__ == "__main__":
    app = StudentManagementApp()
    app.mainloop()
