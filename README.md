# CodeWhiz – Coding Habit Monitor

**CodeWhiz – Coding Habit Monitor** is a lightweight, modular, menu-driven Python console application designed to help developers and students track, categorize, analyze, and improve their daily coding habits.

Developed entirely in Python using core programming fundamentals—**lists, dictionaries, loops, file handling (JSON & TXT), and modular programming**—CodeWhiz turns daily practice sessions into persistent logs, streak metrics, category/language breakdowns, and weekly goal progress reports.

---

## System Block Diagram

```text
+------+     +-----------------+     +-----------------+     +-----------------------+     +----------------+
| User | --> | Menu Controller | --> | Core Operations | --> | File/Database Storage | --> | Output Display |
+------+     +-----------------+     +-----------------+     +-----------------------+     +----------------+
```

---

## Why This Project?

- Encourages practical application of Python fundamentals (`list`, `dict`, `for`/`while` loops, file I/O, modular packages).
- Provides a real-world productivity solution for monitoring daily coding consistency and problem-solving volume.
- Cleanly architected so it can scale later into GUI or web-based dashboards without rewriting core business logic.
- Strengthens debugging, validation, and structured application design skills.

---

## Key Features

- **Add, Update, Delete & Manage Entities**: Full CRUD management for both **Coding Sessions** and **Weekly Coding Goals**.
- **Categorization & Filtering**: Organize sessions by category (`DSA`, `Project`, `Learning`, `Debugging`, `Competitive`, `System Design`, `Other`) and filter by category, programming language, platform, date range, or search keyword.
- **Persistent Storage (JSON & TXT)**:
  - Automatically saves sessions and goals to `data/codewhiz_data.json` so records persist across sessions.
  - Exports formatted, human-readable habit summaries and session histories to `data/habit_report.txt`.
- **Summarized Outputs & Analytics**:
  - Total sessions, active coding days, total hours/minutes, average session duration, and problems solved.
  - Current and longest consecutive daily coding streaks.
  - Visual ASCII breakdown bars by category and programming language.
  - Rolling 7-day progress bars against weekly targets.
- **Zero External Dependencies**: Runs on standard Python 3.9+ out of the box, with built-in sample demo data loading for quick testing.

---

## Project Structure

```text
CodeWhiz/
├── main.py                     # Application entry point
├── codewhiz/
│   ├── __init__.py
│   ├── menu_controller.py      # Menu Controller: interactive menu loop & input handling
│   ├── core_operations.py      # Core Operations: CRUD, filtering, streaks, goals, summaries
│   ├── storage.py              # File/Database Storage: JSON persistence & TXT report export
│   └── output_display.py       # Output Display: formatted tables, progress bars, reports
├── tests/
│   ├── __init__.py
│   └── test_codewhiz.py        # Unit & end-to-end tests (unittest)
├── data/
│   └── .gitkeep                # Runtime storage folder for JSON & TXT files
├── .gitignore
└── README.md
```

---

## Getting Started

### Prerequisites
- Python 3.9 or higher (no third-party packages required)

### Run the Application

```bash
git clone https://github.com/ShaikAsrar123/CodeWhiz.git
cd CodeWhiz
python main.py
```

### Main Menu Options

1. **Add Coding Session** — Log topic, category, language, duration, problems solved, platform, difficulty, date, and notes.
2. **View All Coding Sessions** — Display all logged sessions in a clean tabular view (newest first).
3. **Update Coding Session** — Edit any field of an existing session by ID.
4. **Delete Coding Session** — Remove a session by ID with confirmation.
5. **Filter & Search Sessions** — Filter by category, language, platform, date range, or keyword.
6. **Manage Weekly Goals** — View, add, pause/resume, or delete weekly minute/problem targets.
7. **View Habit Summary & Analytics** — Inspect streaks, category/language breakdowns, and weekly goal completion.
8. **Export Summary Report (`.txt`)** — Save the full analytics report and session log to `data/habit_report.txt`.
9. **Load Sample Demo Data** — Populate 6 sample coding sessions and 2 weekly goals to explore reports immediately.
0. **Exit** — Persist data safely and exit.

---

## Running Tests

Run the built-in test suite with:

```bash
python -m unittest discover -s tests -v
```

---

## Expected Outcome

A functional, lightweight, console-based coding habit monitor with real-world utility, persistent JSON/TXT storage, and a clean modular architecture ready to be extended into GUI or web applications.
