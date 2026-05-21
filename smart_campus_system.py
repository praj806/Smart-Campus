"""
============================================================
  SMART CAMPUS INFORMATION SYSTEM
  Complete Integration: Lab 1 to Lab 8
============================================================
"""

import os
import json
import csv
import math
import shutil
import random
from datetime import datetime

# ─── Graceful optional imports ───────────────────────────
try:
    import numpy as np
    NUMPY_OK = True
except ImportError:
    NUMPY_OK = False

try:
    import pandas as pd
    PANDAS_OK = True
except ImportError:
    PANDAS_OK = False

try:
    import matplotlib
    matplotlib.use("Agg")          # headless / file-based rendering
    import matplotlib.pyplot as plt
    import matplotlib.patches as mpatches
    MATPLOTLIB_OK = True
except ImportError:
    MATPLOTLIB_OK = False


# ════════════════════════════════════════════════════════
#  LAB 1 – Student Registration & Grade Evaluation
# ════════════════════════════════════════════════════════
class Student:
    """Represents a single student (Lab 1 – OOP basics)."""

    GRADE_SCALE = [
        (90, "A+", 4.0), (80, "A",  3.7), (70, "B+", 3.3),
        (60, "B",  3.0), (50, "C+", 2.7), (40, "C",  2.3),
        (0,  "F",  0.0),
    ]

    def __init__(self, student_id: str, name: str, age: int,
                 program: str, email: str):
        self.student_id   = student_id
        self.name         = name
        self.age          = age
        self.program      = program
        self.email        = email
        self.courses      = []      # Lab 2
        self.grades       = {}      # {course_code: mark}
        self.fees_paid    = 0.0     # Lab 5
        self.registered_on = datetime.now().strftime("%Y-%m-%d")

    # ── grade helpers ──────────────────────────────────
    def evaluate_grade(self, mark: float) -> tuple:
        for threshold, letter, gpa in self.GRADE_SCALE:
            if mark >= threshold:
                return letter, gpa
        return "F", 0.0

    def add_grade(self, course_code: str, mark: float):
        self.grades[course_code] = mark

    def calculate_cgpa(self) -> float:
        if not self.grades:
            return 0.0
        total_gpa = sum(self.evaluate_grade(m)[1] for m in self.grades.values())
        return round(total_gpa / len(self.grades), 2)

    def get_status(self) -> str:
        cgpa = self.calculate_cgpa()
        if cgpa >= 3.5:  return "Dean's List 🏆"
        if cgpa >= 2.0:  return "Good Standing ✅"
        if cgpa > 0.0:   return "Probation ⚠️"
        return "No Grades Yet"

    def to_dict(self) -> dict:
        return {
            "student_id":    self.student_id,
            "name":          self.name,
            "age":           self.age,
            "program":       self.program,
            "email":         self.email,
            "courses":       self.courses,
            "grades":        self.grades,
            "fees_paid":     self.fees_paid,
            "registered_on": self.registered_on,
        }

    @classmethod
    def from_dict(cls, d: dict) -> "Student":
        s = cls(d["student_id"], d["name"], d["age"],
                d["program"], d["email"])
        s.courses      = d.get("courses", [])
        s.grades       = d.get("grades", {})
        s.fees_paid    = d.get("fees_paid", 0.0)
        s.registered_on = d.get("registered_on", "N/A")
        return s

    def __str__(self) -> str:
        return (f"[{self.student_id}] {self.name} | {self.program} | "
                f"CGPA: {self.calculate_cgpa()} | {self.get_status()}")


# ════════════════════════════════════════════════════════
#  LAB 2 – Course Enrollment Management
# ════════════════════════════════════════════════════════
class CourseManager:
    """Manages the course catalogue and enrollment (Lab 2)."""

    def __init__(self):
        self.catalogue: dict[str, dict] = {}

    def add_course(self, code: str, title: str, credits: int,
                   capacity: int, instructor: str):
        self.catalogue[code] = {
            "title":      title,
            "credits":    credits,
            "capacity":   capacity,
            "instructor": instructor,
            "enrolled":   [],
        }

    def enroll(self, student: Student, code: str) -> str:
        if code not in self.catalogue:
            return f"❌ Course {code} not found."
        course = self.catalogue[code]
        if student.student_id in course["enrolled"]:
            return f"⚠️  {student.name} already enrolled in {code}."
        if len(course["enrolled"]) >= course["capacity"]:
            return f"❌ {code} is full (capacity {course['capacity']})."
        course["enrolled"].append(student.student_id)
        if code not in student.courses:
            student.courses.append(code)
        return f"✅ {student.name} enrolled in {code} – {course['title']}"

    def drop(self, student: Student, code: str) -> str:
        if code not in self.catalogue:
            return f"❌ Course {code} not found."
        self.catalogue[code]["enrolled"].discard(student.student_id) \
            if isinstance(self.catalogue[code]["enrolled"], set) \
            else (self.catalogue[code]["enrolled"].remove(student.student_id)
                  if student.student_id in self.catalogue[code]["enrolled"] else None)
        if code in student.courses:
            student.courses.remove(code)
        return f"✅ {student.name} dropped from {code}."

    def list_course(self, code: str) -> str:
        if code not in self.catalogue:
            return "Course not found."
        c = self.catalogue[code]
        return (f"\n  {code}: {c['title']}\n"
                f"  Instructor : {c['instructor']}\n"
                f"  Credits    : {c['credits']}\n"
                f"  Enrolled   : {len(c['enrolled'])} / {c['capacity']}")

    def available_courses(self) -> list:
        return [
            f"{code}: {v['title']} ({len(v['enrolled'])}/{v['capacity']} enrolled)"
            for code, v in self.catalogue.items()
        ]


# ════════════════════════════════════════════════════════
#  LAB 3 – Student Record Storage (dict / list / set)
# ════════════════════════════════════════════════════════
class RecordStore:
    """
    In-memory storage using Python's built-in collections (Lab 3).
    dict  → main record by student_id
    list  → ordered insertion log
    set   → unique programs
    """

    def __init__(self):
        self._records:  dict[str, Student] = {}
        self._log:      list[str]          = []
        self._programs: set[str]           = set()

    def add(self, student: Student):
        self._records[student.student_id] = student
        self._log.append(
            f"{datetime.now().strftime('%H:%M:%S')} | ADD | {student.student_id} – {student.name}"
        )
        self._programs.add(student.program)

    def remove(self, sid: str) -> bool:
        if sid in self._records:
            s = self._records.pop(sid)
            self._log.append(
                f"{datetime.now().strftime('%H:%M:%S')} | DEL | {sid} – {s.name}"
            )
            return True
        return False

    def get(self, sid: str) -> "Student | None":
        return self._records.get(sid)

    def all_students(self) -> list:
        return list(self._records.values())

    def unique_programs(self) -> set:
        return self._programs

    def audit_log(self) -> list:
        return self._log

    def __len__(self):
        return len(self._records)


# ════════════════════════════════════════════════════════
#  LAB 4 – Searching and Sorting
# ════════════════════════════════════════════════════════
class SearchSort:
    """Linear search, binary search, bubble sort, quick sort (Lab 4)."""

    @staticmethod
    def linear_search(students: list, query: str) -> list:
        q = query.lower()
        return [s for s in students
                if q in s.name.lower()
                or q in s.student_id.lower()
                or q in s.program.lower()]

    @staticmethod
    def binary_search(sorted_students: list, target_id: str) -> "Student | None":
        lo, hi = 0, len(sorted_students) - 1
        while lo <= hi:
            mid = (lo + hi) // 2
            if sorted_students[mid].student_id == target_id:
                return sorted_students[mid]
            elif sorted_students[mid].student_id < target_id:
                lo = mid + 1
            else:
                hi = mid - 1
        return None

    @staticmethod
    def bubble_sort(students: list, key: str = "name") -> list:
        arr = students[:]
        n = len(arr)
        for i in range(n):
            for j in range(n - i - 1):
                a = getattr(arr[j],   key, "")
                b = getattr(arr[j+1], key, "")
                if str(a) > str(b):
                    arr[j], arr[j+1] = arr[j+1], arr[j]
        return arr

    @staticmethod
    def quick_sort(students: list, key: str = "name") -> list:
        if len(students) <= 1:
            return students
        pivot = getattr(students[len(students)//2], key, "")
        left   = [s for s in students if str(getattr(s, key, "")) < str(pivot)]
        middle = [s for s in students if str(getattr(s, key, "")) == str(pivot)]
        right  = [s for s in students if str(getattr(s, key, "")) > str(pivot)]
        return (SearchSort.quick_sort(left, key)
                + middle
                + SearchSort.quick_sort(right, key))


# ════════════════════════════════════════════════════════
#  LAB 5 – Fee Calculation Using Functions
# ════════════════════════════════════════════════════════
class FeeCalculator:
    """Fee structure and payment logic (Lab 5)."""

    BASE_FEES = {
        "Computer Science":    12000,
        "Data Science":        11500,
        "Software Engineering":13000,
        "Information Technology": 10500,
        "Cybersecurity":       12500,
    }
    CREDIT_RATE  = 350     # per credit hour
    SCHOLARSHIP  = {       # cgpa → discount %
        3.8: 0.50, 3.5: 0.30, 3.0: 0.15,
    }

    @classmethod
    def base_fee(cls, program: str) -> float:
        return cls.BASE_FEES.get(program, 10000)

    @classmethod
    def course_fee(cls, credits: int) -> float:
        return credits * cls.CREDIT_RATE

    @classmethod
    def scholarship_discount(cls, cgpa: float) -> float:
        for threshold in sorted(cls.SCHOLARSHIP, reverse=True):
            if cgpa >= threshold:
                return cls.SCHOLARSHIP[threshold]
        return 0.0

    @classmethod
    def total_fee(cls, student: Student, course_manager: CourseManager) -> dict:
        base     = cls.base_fee(student.program)
        credits  = sum(
            course_manager.catalogue.get(c, {}).get("credits", 3)
            for c in student.courses
        )
        c_fee    = cls.course_fee(credits)
        subtotal = base + c_fee
        disc_pct = cls.scholarship_discount(student.calculate_cgpa())
        discount = subtotal * disc_pct
        total    = subtotal - discount
        balance  = max(0.0, total - student.fees_paid)
        return {
            "base_fee":        base,
            "course_fee":      c_fee,
            "subtotal":        subtotal,
            "scholarship_pct": disc_pct * 100,
            "discount":        discount,
            "total_due":       total,
            "paid":            student.fees_paid,
            "balance":         balance,
        }

    @staticmethod
    def record_payment(student: Student, amount: float) -> str:
        student.fees_paid += amount
        return f"✅ Payment of RM {amount:,.2f} recorded for {student.name}."


# ════════════════════════════════════════════════════════
#  LAB 6 – File-Based Academic Record Management
# ════════════════════════════════════════════════════════
class FileManager:
    """JSON and CSV persistence (Lab 6)."""

    DATA_DIR = "campus_data"

    @classmethod
    def _ensure_dir(cls):
        os.makedirs(cls.DATA_DIR, exist_ok=True)

    # ── JSON ──────────────────────────────────────────
    @classmethod
    def save_json(cls, store: RecordStore, filename="students.json"):
        cls._ensure_dir()
        path = os.path.join(cls.DATA_DIR, filename)
        data = {sid: s.to_dict() for sid, s in store._records.items()}
        with open(path, "w", encoding="utf-8") as f:
            json.dump(data, f, indent=2)
        return f"✅ Saved {len(data)} records → {path}"

    @classmethod
    def load_json(cls, store: RecordStore, filename="students.json"):
        path = os.path.join(cls.DATA_DIR, filename)
        if not os.path.exists(path):
            return f"⚠️  File not found: {path}"
        with open(path, "r", encoding="utf-8") as f:
            data = json.load(f)
        count = 0
        for sid, d in data.items():
            if sid not in store._records:
                store.add(Student.from_dict(d))
                count += 1
        return f"✅ Loaded {count} new records from {path}"

    # ── CSV ───────────────────────────────────────────
    @classmethod
    def export_csv(cls, store: RecordStore, filename="report.csv"):
        cls._ensure_dir()
        path = os.path.join(cls.DATA_DIR, filename)
        rows = []
        for s in store.all_students():
            rows.append({
                "ID":       s.student_id,
                "Name":     s.name,
                "Program":  s.program,
                "CGPA":     s.calculate_cgpa(),
                "Status":   s.get_status(),
                "Courses":  "; ".join(s.courses),
                "Fees Paid":s.fees_paid,
            })
        if not rows:
            return "⚠️  No records to export."
        with open(path, "w", newline="", encoding="utf-8") as f:
            writer = csv.DictWriter(f, fieldnames=rows[0].keys())
            writer.writeheader()
            writer.writerows(rows)
        return f"✅ CSV exported → {path}  ({len(rows)} rows)"

    # ── Academic transcript ───────────────────────────
    @classmethod
    def write_transcript(cls, student: Student, course_manager: CourseManager):
        cls._ensure_dir()
        path = os.path.join(cls.DATA_DIR, f"transcript_{student.student_id}.txt")
        lines = [
            "=" * 55,
            "  OFFICIAL ACADEMIC TRANSCRIPT",
            "  Smart Campus Information System",
            "=" * 55,
            f"  Name       : {student.name}",
            f"  Student ID : {student.student_id}",
            f"  Program    : {student.program}",
            f"  Email      : {student.email}",
            f"  Registered : {student.registered_on}",
            "-" * 55,
            f"  {'Course':<30} {'Mark':>6}  {'Grade':>6}",
            "-" * 55,
        ]
        for code, mark in student.grades.items():
            title  = course_manager.catalogue.get(code, {}).get("title", code)
            letter = student.evaluate_grade(mark)[0]
            lines.append(f"  {title:<30} {mark:>6.1f}  {letter:>6}")
        lines += [
            "-" * 55,
            f"  CGPA   : {student.calculate_cgpa():.2f}",
            f"  Status : {student.get_status()}",
            "=" * 55,
            f"  Generated: {datetime.now().strftime('%Y-%m-%d %H:%M')}",
        ]
        with open(path, "w", encoding="utf-8") as f:
            f.write("\n".join(lines))
        return f"✅ Transcript saved → {path}"


# ════════════════════════════════════════════════════════
#  LAB 7 – Directory Scanning with Exception Handling
# ════════════════════════════════════════════════════════
class DirectoryScanner:
    """Scan campus_data directory; robust exception handling (Lab 7)."""

    @staticmethod
    def scan(directory: str = "campus_data") -> dict:
        result = {
            "directory": directory,
            "exists":    False,
            "files":     [],
            "errors":    [],
            "summary":   {},
        }
        try:
            if not os.path.exists(directory):
                raise FileNotFoundError(f"Directory '{directory}' does not exist.")
            result["exists"] = True
            ext_count: dict[str, int] = {}
            for entry in os.scandir(directory):
                try:
                    if entry.is_file():
                        size = entry.stat().st_size
                        ext  = os.path.splitext(entry.name)[1].lower() or "no-ext"
                        ext_count[ext] = ext_count.get(ext, 0) + 1
                        result["files"].append({
                            "name":     entry.name,
                            "size_kb":  round(size / 1024, 2),
                            "modified": datetime.fromtimestamp(
                                entry.stat().st_mtime).strftime("%Y-%m-%d %H:%M"),
                            "ext":      ext,
                        })
                except PermissionError as pe:
                    result["errors"].append(f"Permission denied: {entry.name} – {pe}")
                except OSError as oe:
                    result["errors"].append(f"OS error on {entry.name}: {oe}")
            result["summary"] = {
                "total_files": len(result["files"]),
                "by_extension": ext_count,
                "total_kb": round(
                    sum(f["size_kb"] for f in result["files"]), 2),
            }
        except FileNotFoundError as e:
            result["errors"].append(str(e))
        except PermissionError as e:
            result["errors"].append(f"Cannot access directory: {e}")
        except Exception as e:
            result["errors"].append(f"Unexpected error: {e}")
        return result

    @staticmethod
    def cleanup(directory: str = "campus_data") -> str:
        """Remove the entire data directory (for demo reset)."""
        try:
            if os.path.exists(directory):
                shutil.rmtree(directory)
                return f"✅ Cleaned up '{directory}'"
            return f"⚠️  '{directory}' not found – nothing to clean."
        except Exception as e:
            return f"❌ Cleanup failed: {e}"


# ════════════════════════════════════════════════════════
#  LAB 8 – Student Performance Analytics
#          (NumPy · Pandas · Matplotlib)
# ════════════════════════════════════════════════════════
class Analytics:
    """Performance analysis with NumPy, Pandas, Matplotlib (Lab 8)."""

    CHART_DIR = "campus_data/charts"

    @classmethod
    def _ensure_chart_dir(cls):
        os.makedirs(cls.CHART_DIR, exist_ok=True)

    # ── NumPy statistics ──────────────────────────────
    @classmethod
    def numpy_stats(cls, store: RecordStore) -> dict:
        if not NUMPY_OK:
            return {"error": "NumPy not installed."}
        students = store.all_students()
        if not students:
            return {"error": "No students."}
        cgpas = np.array([s.calculate_cgpa() for s in students], dtype=float)
        all_marks = np.array(
            [m for s in students for m in s.grades.values()], dtype=float
        )
        stats = {
            "mean_cgpa":   round(float(np.mean(cgpas)),   2),
            "median_cgpa": round(float(np.median(cgpas)), 2),
            "std_cgpa":    round(float(np.std(cgpas)),    2),
            "max_cgpa":    round(float(np.max(cgpas)),    2),
            "min_cgpa":    round(float(np.min(cgpas)),    2),
        }
        if all_marks.size:
            stats.update({
                "mean_mark":   round(float(np.mean(all_marks)),   2),
                "median_mark": round(float(np.median(all_marks)), 2),
                "std_mark":    round(float(np.std(all_marks)),    2),
                "percentile_25": round(float(np.percentile(all_marks, 25)), 2),
                "percentile_75": round(float(np.percentile(all_marks, 75)), 2),
            })
        return stats

    # ── Pandas summary table ──────────────────────────
    @classmethod
    def pandas_report(cls, store: RecordStore) -> str:
        if not PANDAS_OK:
            return "Pandas not installed."
        students = store.all_students()
        if not students:
            return "No student data."
        rows = []
        for s in students:
            for code, mark in s.grades.items():
                rows.append({
                    "ID":      s.student_id,
                    "Name":    s.name,
                    "Program": s.program,
                    "Course":  code,
                    "Mark":    mark,
                    "Grade":   s.evaluate_grade(mark)[0],
                    "CGPA":    s.calculate_cgpa(),
                })
        df = pd.DataFrame(rows)
        summary  = df.groupby("Program")["Mark"].agg(["mean","max","min","count"])
        summary.columns = ["Avg Mark","Max","Min","# Grades"]
        summary = summary.round(2)
        out = "\n  ── Pandas Programme Summary ──\n"
        out += summary.to_string()
        out += "\n\n  ── Top 5 Students by CGPA ──\n"
        top5 = (df.drop_duplicates("ID")[["ID","Name","Program","CGPA"]]
                  .sort_values("CGPA", ascending=False)
                  .head(5)
                  .to_string(index=False))
        out += top5
        return out

    # ── Matplotlib charts ─────────────────────────────
    @classmethod
    def generate_charts(cls, store: RecordStore) -> list:
        if not MATPLOTLIB_OK:
            return ["Matplotlib not installed – skipping charts."]
        students = store.all_students()
        if not students:
            return ["No data for charts."]
        cls._ensure_chart_dir()
        saved = []

        # colour palette
        COLORS = ["#4F86C6", "#F4845F", "#52BF8C", "#A374DB",
                  "#F2C84B", "#E87461", "#5BB8D4"]

        # 1. CGPA Distribution (histogram)
        cgpas = [s.calculate_cgpa() for s in students]
        fig, ax = plt.subplots(figsize=(7, 4))
        ax.hist(cgpas, bins=10, range=(0, 4), color=COLORS[0],
                edgecolor="white", linewidth=0.8)
        ax.set_title("CGPA Distribution", fontweight="bold")
        ax.set_xlabel("CGPA"); ax.set_ylabel("# Students")
        ax.set_facecolor("#F8F9FA"); fig.patch.set_facecolor("#FFFFFF")
        p = os.path.join(cls.CHART_DIR, "cgpa_distribution.png")
        fig.savefig(p, dpi=120, bbox_inches="tight"); plt.close()
        saved.append(p)

        # 2. Students per Programme (bar)
        prog_count: dict[str, int] = {}
        for s in students:
            prog_count[s.program] = prog_count.get(s.program, 0) + 1
        fig, ax = plt.subplots(figsize=(8, 4))
        ax.bar(list(prog_count.keys()), list(prog_count.values()),
               color=COLORS[:len(prog_count)], edgecolor="white")
        ax.set_title("Students per Programme", fontweight="bold")
        ax.set_ylabel("Count")
        plt.xticks(rotation=20, ha="right", fontsize=8)
        ax.set_facecolor("#F8F9FA"); fig.patch.set_facecolor("#FFFFFF")
        p = os.path.join(cls.CHART_DIR, "students_per_program.png")
        fig.savefig(p, dpi=120, bbox_inches="tight"); plt.close()
        saved.append(p)

        # 3. Average mark per course (horizontal bar)
        course_marks: dict[str, list] = {}
        for s in students:
            for code, mark in s.grades.items():
                course_marks.setdefault(code, []).append(mark)
        if course_marks:
            codes = list(course_marks.keys())
            avgs  = [sum(v)/len(v) for v in course_marks.values()]
            fig, ax = plt.subplots(figsize=(7, max(3, len(codes)*0.55)))
            bars = ax.barh(codes, avgs,
                           color=COLORS[:len(codes)], edgecolor="white")
            ax.set_xlim(0, 100)
            for bar, val in zip(bars, avgs):
                ax.text(bar.get_width() + 0.5, bar.get_y() + bar.get_height()/2,
                        f"{val:.1f}", va="center", fontsize=8)
            ax.set_title("Average Mark per Course", fontweight="bold")
            ax.set_xlabel("Average Mark")
            ax.set_facecolor("#F8F9FA"); fig.patch.set_facecolor("#FFFFFF")
            p = os.path.join(cls.CHART_DIR, "avg_mark_per_course.png")
            fig.savefig(p, dpi=120, bbox_inches="tight"); plt.close()
            saved.append(p)

        # 4. Academic status pie chart
        status_count: dict[str, int] = {}
        for s in students:
            k = s.get_status().split(" ")[0] + " " + s.get_status().split(" ")[1]
            status_count[k] = status_count.get(k, 0) + 1
        if status_count:
            fig, ax = plt.subplots(figsize=(6, 5))
            wedges, texts, autotexts = ax.pie(
                list(status_count.values()),
                labels=list(status_count.keys()),
                autopct="%1.0f%%",
                colors=COLORS[:len(status_count)],
                startangle=140,
                wedgeprops={"edgecolor": "white", "linewidth": 1.5},
            )
            ax.set_title("Academic Status Distribution", fontweight="bold")
            p = os.path.join(cls.CHART_DIR, "academic_status.png")
            fig.savefig(p, dpi=120, bbox_inches="tight"); plt.close()
            saved.append(p)

        return saved


# ════════════════════════════════════════════════════════
#  SYSTEM FACADE  – ties all modules together
# ════════════════════════════════════════════════════════
class SmartCampusSystem:
    """Top-level controller (integration layer)."""

    def __init__(self):
        self.store          = RecordStore()
        self.course_manager = CourseManager()
        self.fee_calc       = FeeCalculator()
        self.search_sort    = SearchSort()
        self.file_manager   = FileManager()
        self.scanner        = DirectoryScanner()
        self.analytics      = Analytics()
        self._seed_catalogue()

    # ── Pre-load sample courses ───────────────────────
    def _seed_catalogue(self):
        courses = [
            ("CS101", "Intro to Programming",       3, 40, "Dr. Aisha"),
            ("CS201", "Data Structures",             3, 35, "Dr. Rajan"),
            ("CS301", "Database Systems",            3, 30, "Prof. Mei"),
            ("DS101", "Statistics for Data Science", 3, 35, "Dr. Farah"),
            ("DS201", "Machine Learning",            4, 25, "Prof. Siva"),
            ("SE101", "Software Engineering",        3, 40, "Dr. Wong"),
            ("IT101", "Networking Fundamentals",     3, 35, "Dr. Lim"),
            ("CY101", "Cybersecurity Basics",        3, 30, "Prof. Omar"),
        ]
        for c in courses:
            self.course_manager.add_course(*c)

    # ── Demo data generator ───────────────────────────
    def seed_demo_students(self, count: int = 12):
        names = [
            "Aryan Sharma","Mei Lin","Farah Aziz","Rohan Patel",
            "Siti Nabilah","Daniel Tan","Aisha Mohamed","Wei Chen",
            "Priya Nair","Ahmad Zaki","Lin Xiao","Kavitha Raj",
        ]
        programs = list(FeeCalculator.BASE_FEES.keys())
        course_pool = list(self.course_manager.catalogue.keys())

        for i in range(min(count, len(names))):
            sid   = f"CS{2024+i:04d}"
            prog  = programs[i % len(programs)]
            email = names[i].lower().replace(" ", ".") + "@campus.edu"
            s     = Student(sid, names[i], random.randint(18, 25), prog, email)
            chosen = random.sample(course_pool, k=random.randint(2, 4))
            for code in chosen:
                self.course_manager.enroll(s, code)
                mark = round(random.gauss(72, 15), 1)
                mark = max(0, min(100, mark))
                s.add_grade(code, mark)
            s.fees_paid = random.choice([0, 2000, 5000, 10000])
            self.store.add(s)
        return f"✅ {min(count, len(names))} demo students seeded."


# ════════════════════════════════════════════════════════
#  MAIN DEMO RUNNER
# ════════════════════════════════════════════════════════
def banner(title: str):
    w = 60
    print("\n" + "═" * w)
    print(f"  {title}")
    print("═" * w)

def section(lab: str, title: str):
    print(f"\n{'─'*60}")
    print(f"  {lab}: {title}")
    print(f"{'─'*60}")

def run_demo():
    print("╔" + "═"*58 + "╗")
    print("║   SMART CAMPUS INFORMATION SYSTEM – FULL INTEGRATION  ║")
    print("║   Labs 1–8 | Python Mini-Project                       ║")
    print("╚" + "═"*58 + "╝")

    sys = SmartCampusSystem()

    # ── LAB 1: Registration & Grade Evaluation ────────
    section("LAB 1", "Student Registration & Grade Evaluation")
    alice = Student("CS2030", "Alice Tan", 20, "Computer Science", "alice@campus.edu")
    bob   = Student("DS2031", "Bob Rajan", 21, "Data Science", "bob@campus.edu")
    sys.store.add(alice); sys.store.add(bob)

    alice.add_grade("CS101", 92); alice.add_grade("CS201", 85)
    alice.add_grade("CS301", 78)
    bob.add_grade("DS101", 65);   bob.add_grade("DS201", 55)

    for s in [alice, bob]:
        print(f"\n  {s}")
        for code, mark in s.grades.items():
            letter, gpa = s.evaluate_grade(mark)
            print(f"    {code}: {mark} → {letter} (GPA pts: {gpa})")

    # ── LAB 2: Course Enrollment ──────────────────────
    section("LAB 2", "Course Enrollment Management")
    print(sys.course_manager.enroll(alice, "CS101"))
    print(sys.course_manager.enroll(alice, "CS201"))
    print(sys.course_manager.enroll(bob,   "DS101"))
    print(sys.course_manager.enroll(bob,   "DS201"))
    print(sys.course_manager.enroll(alice, "CS101"))   # duplicate
    print("\n  Available courses:")
    for c in sys.course_manager.available_courses()[:4]:
        print("   •", c)

    # ── LAB 3: Record Storage ─────────────────────────
    section("LAB 3", "Student Record Storage (dict/list/set)")
    print(f"  Total students stored : {len(sys.store)}")
    print(f"  Unique programmes     : {sys.store.unique_programs()}")
    print(f"  Audit log (last 4)    :")
    for entry in sys.store.audit_log()[-4:]:
        print(f"    {entry}")

    # ── LAB 4: Search & Sort ──────────────────────────
    section("LAB 4", "Searching & Sorting")
    sys.seed_demo_students()   # add 12 demo students
    all_s = sys.store.all_students()

    results = SearchSort.linear_search(all_s, "Tan")
    print(f"  Linear search 'Tan': {[s.name for s in results]}")

    sorted_bubble = SearchSort.bubble_sort(all_s, key="name")
    print(f"  Bubble-sort (name, first 5): {[s.name for s in sorted_bubble[:5]]}")

    sorted_quick  = SearchSort.quick_sort(all_s, key="student_id")
    target = sorted_quick[3].student_id
    found  = SearchSort.binary_search(sorted_quick, target)
    print(f"  Binary search '{target}': {'Found – ' + found.name if found else 'Not found'}")

    # ── LAB 5: Fee Calculation ────────────────────────
    section("LAB 5", "Fee Calculation")
    for student in [alice, bob]:
        fees = sys.fee_calc.total_fee(student, sys.course_manager)
        print(f"\n  [{student.name}]")
        for k, v in fees.items():
            label = k.replace("_", " ").title()
            val   = f"RM {v:,.2f}" if isinstance(v, float) and k != "scholarship_pct" else \
                    f"{v:.1f} %" if k == "scholarship_pct" else v
            print(f"    {label:<20}: {val}")
        print(FeeCalculator.record_payment(alice, 5000))

    # ── LAB 6: File Management ────────────────────────
    section("LAB 6", "File-Based Academic Record Management")
    print(sys.file_manager.save_json(sys.store))
    print(sys.file_manager.export_csv(sys.store))
    for s in [alice, bob]:
        print(sys.file_manager.write_transcript(s, sys.course_manager))

    # test reload
    fresh_store = RecordStore()
    print(sys.file_manager.load_json(fresh_store))
    print(f"  Reloaded store has {len(fresh_store)} students.")

    # ── LAB 7: Directory Scanning ─────────────────────
    section("LAB 7", "Directory Scanning with Exception Handling")
    scan = sys.scanner.scan("campus_data")
    if scan["exists"]:
        s = scan["summary"]
        print(f"  Total files  : {s['total_files']}")
        print(f"  Total size   : {s['total_kb']} KB")
        print(f"  By extension : {s['by_extension']}")
        print(f"\n  File listing:")
        for f in scan["files"]:
            print(f"    {f['name']:<35} {f['size_kb']:>6} KB  {f['modified']}")
    if scan["errors"]:
        print("  Errors:", scan["errors"])

    # bad path test
    bad = sys.scanner.scan("nonexistent_path")
    print(f"\n  Scanning bad path → {bad['errors'][0]}")

    # ── LAB 8: Analytics ──────────────────────────────
    section("LAB 8", "Student Performance Analytics")

    # NumPy
    if NUMPY_OK:
        stats = sys.analytics.numpy_stats(sys.store)
        print("\n  [NumPy Stats]")
        for k, v in stats.items():
            print(f"    {k:<20}: {v}")
    else:
        print("  NumPy not available.")

    # Pandas
    if PANDAS_OK:
        print("\n" + sys.analytics.pandas_report(sys.store))
    else:
        print("  Pandas not available.")

    # Matplotlib
    if MATPLOTLIB_OK:
        charts = sys.analytics.generate_charts(sys.store)
        print("\n  [Charts saved]")
        for c in charts:
            print(f"    📊 {c}")
    else:
        print("  Matplotlib not available – no charts generated.")

    # ── Final summary ─────────────────────────────────
    banner("SYSTEM SUMMARY")
    total = len(sys.store)
    progs = sys.store.unique_programs()
    all_cgpas = [s.calculate_cgpa() for s in sys.store.all_students() if s.calculate_cgpa() > 0]
    print(f"  Total registered students : {total}")
    print(f"  Programmes offered        : {len(progs)}")
    if all_cgpas:
        print(f"  Average CGPA              : {sum(all_cgpas)/len(all_cgpas):.2f}")
        top = max(sys.store.all_students(), key=lambda s: s.calculate_cgpa())
        print(f"  Top student               : {top.name} (CGPA {top.calculate_cgpa()})")
    print(f"  Courses in catalogue      : {len(sys.course_manager.catalogue)}")
    print(f"\n  NumPy      : {'✅' if NUMPY_OK else '❌ not installed'}")
    print(f"  Pandas     : {'✅' if PANDAS_OK else '❌ not installed'}")
    print(f"  Matplotlib : {'✅' if MATPLOTLIB_OK else '❌ not installed'}")
    print("\n  All 8 modules demonstrated successfully! 🎓")
    print("═" * 60)


if __name__ == "__main__":
    run_demo()
