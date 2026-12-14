"""Menu Controller module for CodeWhiz – Coding Habit Monitor.

Manages user interaction, validates console inputs, dispatches commands to
Core Operations, persists updates via Storage, and renders results through
Output Display.
"""

from pathlib import Path
from typing import Any, Callable, Dict, Optional

from codewhiz import core_operations as ops
from codewhiz import output_display as display
from codewhiz import storage

InputFn = Callable[[str], str]
OutputFn = Callable[[str], None]


class MenuController:
    """Interactive menu-driven controller for CodeWhiz."""

    def __init__(
        self,
        data_file: Path = storage.DEFAULT_JSON_FILE,
        report_file: Path = storage.DEFAULT_TXT_REPORT,
        input_fn: InputFn = input,
        output_fn: OutputFn = print,
    ) -> None:
        self.data_file = Path(data_file)
        self.report_file = Path(report_file)
        self.input_fn = input_fn
        self.output_fn = output_fn
        self.store: Dict[str, Any] = storage.load_data(self.data_file)

    def _prompt(self, label: str, default: Optional[str] = None) -> str:
        """Prompt the user and return trimmed input, falling back to default."""
        suffix = f" [{default}]" if default is not None else ""
        value = self.input_fn(f"{label}{suffix}: ").strip()
        if not value and default is not None:
            return default
        return value

    def _prompt_int(
        self,
        label: str,
        default: Optional[int] = None,
        allow_zero: bool = False,
    ) -> int:
        """Prompt until a valid integer satisfying bounds is entered."""
        while True:
            raw = self._prompt(label, str(default) if default is not None else None)
            try:
                num = int(raw)
                if allow_zero and num < 0:
                    self.output_fn("Please enter 0 or a positive number.")
                    continue
                if not allow_zero and num <= 0:
                    self.output_fn("Please enter a positive number greater than 0.")
                    continue
                return num
            except ValueError:
                self.output_fn("Invalid number. Please enter digits only.")

    def _save(self) -> None:
        """Persist the current in-memory store to JSON."""
        storage.save_data(self.store, self.data_file)

    def handle_add_session(self) -> None:
        """Collect fields and add a new coding session."""
        self.output_fn("\n--- Add Coding Session ---")
        self.output_fn(f"Suggested categories: {', '.join(ops.CATEGORIES)}")

        topic = self._prompt("Topic / Task")
        category = self._prompt("Category", "DSA")
        language = self._prompt("Programming Language", "Python")
        duration = self._prompt_int("Duration (minutes)")
        problems = self._prompt_int("Problems Solved", default=0, allow_zero=True)
        platform = self._prompt("Platform", "Local IDE")
        difficulty = self._prompt("Difficulty (Easy/Medium/Hard/Mixed)", "Mixed")
        session_date = self._prompt("Date (YYYY-MM-DD, Enter for today)", "")
        notes = self._prompt("Notes (optional)", "")

        session = ops.add_session(
            self.store,
            topic=topic,
            category=category,
            language=language,
            duration_minutes=duration,
            problems_solved=problems,
            platform=platform,
            difficulty=difficulty,
            session_date=session_date or None,
            notes=notes,
        )
        self._save()
        self.output_fn(f"\n[OK] Added session #{session['id']}: {session['topic']} ({session['date']}).")

    def handle_view_sessions(self) -> None:
        """Display all recorded coding sessions sorted newest-first."""
        ordered = ops.filter_sessions(self.store["sessions"])
        self.output_fn(display.render_sessions_table(ordered))

    def handle_update_session(self) -> None:
        """Update an existing coding session selected by ID."""
        self.handle_view_sessions()
        if not self.store["sessions"]:
            return

        session_id = self._prompt_int("Enter Session ID to update")
        existing = ops.get_session_by_id(self.store, session_id)
        if existing is None:
            self.output_fn(f"No session found with ID {session_id}.")
            return

        self.output_fn("Press Enter to keep the current value.")
        topic = self._prompt("Topic", existing["topic"])
        category = self._prompt("Category", existing["category"])
        language = self._prompt("Language", existing["language"])
        duration = self._prompt_int("Duration (minutes)", default=existing["duration_minutes"])
        problems = self._prompt_int(
            "Problems Solved", default=existing["problems_solved"], allow_zero=True
        )
        platform = self._prompt("Platform", existing["platform"])
        difficulty = self._prompt("Difficulty", existing["difficulty"])
        session_date = self._prompt("Date (YYYY-MM-DD)", existing["date"])
        notes = self._prompt("Notes", existing["notes"])

        ops.update_session(
            self.store,
            session_id,
            topic=topic,
            category=category,
            language=language,
            duration_minutes=duration,
            problems_solved=problems,
            platform=platform,
            difficulty=difficulty,
            date=session_date,
            notes=notes,
        )
        self._save()
        self.output_fn(f"\n[OK] Session #{session_id} updated successfully.")

    def handle_delete_session(self) -> None:
        """Delete a coding session after confirmation."""
        self.handle_view_sessions()
        if not self.store["sessions"]:
            return

        session_id = self._prompt_int("Enter Session ID to delete")
        existing = ops.get_session_by_id(self.store, session_id)
        if existing is None:
            self.output_fn(f"No session found with ID {session_id}.")
            return

        confirm = self._prompt(f"Delete '{existing['topic']}' ({existing['date']})? (y/n)", "n")
        if confirm.lower() != "y":
            self.output_fn("Deletion cancelled.")
            return

        ops.delete_session(self.store, session_id)
        self._save()
        self.output_fn(f"\n[OK] Deleted session #{session_id}.")

    def handle_filter_sessions(self) -> None:
        """Filter sessions by category, language, platform, date range, or keyword."""
        self.output_fn("\n--- Filter & Search Sessions (leave blank to skip any filter) ---")
        category = self._prompt("Category", "")
        language = self._prompt("Language", "")
        platform = self._prompt("Platform", "")
        date_from = self._prompt("From Date (YYYY-MM-DD)", "")
        date_to = self._prompt("To Date (YYYY-MM-DD)", "")
        keyword = self._prompt("Search Keyword", "")

        filtered = ops.filter_sessions(
            self.store["sessions"],
            category=category or None,
            language=language or None,
            platform=platform or None,
            date_from=date_from or None,
            date_to=date_to or None,
            keyword=keyword or None,
        )
        self.output_fn(display.render_sessions_table(filtered, title="Filtered Coding Sessions"))

    def handle_manage_goals(self) -> None:
        """Sub-menu for viewing, adding, updating, and deleting weekly goals."""
        while True:
            self.output_fn(
                "\n--- Weekly Goals Menu ---\n"
                "  1. View Goals\n"
                "  2. Add Goal\n"
                "  3. Toggle Goal Active/Paused\n"
                "  4. Delete Goal\n"
                "  0. Back to Main Menu\n"
            )
            choice = self._prompt("Choose an option")
            if choice == "1":
                self.output_fn(display.render_goals_table(self.store["goals"]))
            elif choice == "2":
                title = self._prompt("Goal Title")
                category = self._prompt("Category (or 'All')", "All")
                target_mins = self._prompt_int("Weekly Target Minutes", default=300, allow_zero=True)
                target_probs = self._prompt_int("Weekly Target Problems", default=0, allow_zero=True)
                goal = ops.add_goal(
                    self.store,
                    title=title,
                    category=category,
                    target_minutes_per_week=target_mins,
                    target_problems_per_week=target_probs,
                )
                self._save()
                self.output_fn(f"\n[OK] Added goal #{goal['id']}: {goal['title']}.")
            elif choice == "3":
                self.output_fn(display.render_goals_table(self.store["goals"]))
                if not self.store["goals"]:
                    continue
                goal_id = self._prompt_int("Enter Goal ID to toggle")
                goal = ops.get_goal_by_id(self.store, goal_id)
                if goal is None:
                    self.output_fn(f"No goal found with ID {goal_id}.")
                    continue
                updated = ops.update_goal(self.store, goal_id, active=not goal.get("active", True))
                self._save()
                state = "Active" if updated["active"] else "Paused"
                self.output_fn(f"\n[OK] Goal #{goal_id} is now {state}.")
            elif choice == "4":
                self.output_fn(display.render_goals_table(self.store["goals"]))
                if not self.store["goals"]:
                    continue
                goal_id = self._prompt_int("Enter Goal ID to delete")
                ops.delete_goal(self.store, goal_id)
                self._save()
                self.output_fn(f"\n[OK] Deleted goal #{goal_id}.")
            elif choice == "0":
                break
            else:
                self.output_fn("Invalid choice. Please select 0-4.")

    def handle_view_summary(self) -> None:
        """Compute and display the complete coding habit analytics report."""
        summary = ops.summarize_habits(self.store)
        self.output_fn("\n" + display.render_summary_report(summary))

    def handle_export_report(self) -> None:
        """Export the habit summary and full session list to a TXT file."""
        summary = ops.summarize_habits(self.store)
        ordered = ops.filter_sessions(self.store["sessions"])
        report_content = (
            display.render_summary_report(summary)
            + "\n\n"
            + display.render_sessions_table(ordered, title="Session Log History")
        )
        saved_path = storage.export_text_report(report_content, self.report_file)
        self.output_fn(f"\n[OK] Report exported to {saved_path}")

    def handle_load_sample_data(self) -> None:
        """Load demonstration coding sessions and goals."""
        if self.store["sessions"]:
            confirm = self._prompt(
                "Existing sessions found. Append sample demo sessions anyway? (y/n)", "n"
            )
            if confirm.lower() != "y":
                self.output_fn("Sample data load cancelled.")
                return
        added = ops.load_sample_data(self.store)
        self._save()
        self.output_fn(f"\n[OK] Loaded {added} sample coding sessions and demo goals.")

    def dispatch(self, choice: str) -> bool:
        """Execute a single menu action. Returns False to exit, True to continue."""
        actions = {
            "1": self.handle_add_session,
            "2": self.handle_view_sessions,
            "3": self.handle_update_session,
            "4": self.handle_delete_session,
            "5": self.handle_filter_sessions,
            "6": self.handle_manage_goals,
            "7": self.handle_view_summary,
            "8": self.handle_export_report,
            "9": self.handle_load_sample_data,
        }
        if choice == "0":
            self._save()
            self.output_fn("\nData saved. Keep coding consistently — goodbye!")
            return False

        handler = actions.get(choice)
        if handler is None:
            self.output_fn("Invalid option. Please choose a number from 0 to 9.")
            return True

        try:
            handler()
        except (ValueError, KeyError) as exc:
            self.output_fn(f"\n[Error] {exc}")
        return True

    def run(self) -> None:
        """Start the interactive menu loop."""
        self.output_fn(display.render_banner())
        running = True
        while running:
            self.output_fn(display.render_main_menu())
            try:
                choice = self._prompt("Select an option (0-9)")
            except (EOFError, KeyboardInterrupt):
                self._save()
                self.output_fn("\nSession interrupted. Data saved safely. Goodbye!")
                break
            running = self.dispatch(choice)
