"""Unit and integration tests for CodeWhiz – Coding Habit Monitor."""

from datetime import date, timedelta
from pathlib import Path
import tempfile
import unittest

from codewhiz import core_operations as ops
from codewhiz import output_display as display
from codewhiz import storage
from codewhiz.menu_controller import MenuController


class TestStorage(unittest.TestCase):
    def test_load_missing_returns_empty_store(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "missing.json"
            data = storage.load_data(path)
            self.assertEqual(data["sessions"], [])
            self.assertEqual(data["goals"], [])
            self.assertEqual(data["next_session_id"], 1)

    def test_save_and_reload_json(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "store.json"
            store = storage.create_empty_store()
            ops.add_session(
                store,
                topic="Two Pointers",
                category="dsa",
                language="Python",
                duration_minutes=45,
                problems_solved=3,
                session_date="2026-12-10",
            )
            storage.save_data(store, path)
            loaded = storage.load_data(path)
            self.assertEqual(len(loaded["sessions"]), 1)
            self.assertEqual(loaded["sessions"][0]["category"], "DSA")
            self.assertEqual(loaded["next_session_id"], 2)

    def test_corrupted_json_raises_value_error(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "broken.json"
            path.write_text("{not valid json", encoding="utf-8")
            with self.assertRaises(ValueError):
                storage.load_data(path)

    def test_export_text_report(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "report.txt"
            out = storage.export_text_report("Sample Report", path)
            self.assertTrue(out.exists())
            self.assertEqual(out.read_text(encoding="utf-8"), "Sample Report\n")


class TestCoreOperations(unittest.TestCase):
    def setUp(self) -> None:
        self.store = storage.create_empty_store()

    def test_add_update_delete_session(self) -> None:
        s = ops.add_session(
            self.store,
            topic="Recursion Basics",
            category="DSA",
            language="Python",
            duration_minutes=60,
            problems_solved=4,
            platform="LeetCode",
            session_date="2026-12-12",
        )
        self.assertEqual(s["id"], 1)

        updated = ops.update_session(self.store, 1, duration_minutes=90, problems_solved=6)
        self.assertEqual(updated["duration_minutes"], 90)
        self.assertEqual(updated["problems_solved"], 6)

        removed = ops.delete_session(self.store, 1)
        self.assertEqual(removed["topic"], "Recursion Basics")
        self.assertEqual(len(self.store["sessions"]), 0)

    def test_validation_rejects_invalid_inputs(self) -> None:
        with self.assertRaises(ValueError):
            ops.add_session(self.store, topic="", category="DSA", language="Python", duration_minutes=30)
        with self.assertRaises(ValueError):
            ops.add_session(self.store, topic="Graphs", category="DSA", language="Python", duration_minutes=0)
        with self.assertRaises(ValueError):
            ops.add_session(
                self.store,
                topic="Graphs",
                category="DSA",
                language="Python",
                duration_minutes=30,
                session_date="12-12-2026",
            )
        with self.assertRaises(KeyError):
            ops.delete_session(self.store, 999)

    def test_filter_sessions(self) -> None:
        ops.add_session(self.store, "Binary Trees", "DSA", "Python", 50, 3, "LeetCode", session_date="2026-12-10")
        ops.add_session(self.store, "Portfolio CLI", "Project", "Python", 120, 0, "VS Code", session_date="2026-12-12")
        ops.add_session(self.store, "STL Vectors", "DSA", "C++", 40, 2, "Codeforces", session_date="2026-12-14")

        dsa = ops.filter_sessions(self.store["sessions"], category="dsa")
        self.assertEqual(len(dsa), 2)
        self.assertEqual(dsa[0]["date"], "2026-12-14")

        cpp = ops.filter_sessions(self.store["sessions"], language="c++")
        self.assertEqual(len(cpp), 1)

        ranged = ops.filter_sessions(
            self.store["sessions"], date_from="2026-12-11", date_to="2026-12-13", keyword="cli"
        )
        self.assertEqual(len(ranged), 1)
        self.assertEqual(ranged[0]["topic"], "Portfolio CLI")

    def test_streaks_and_summary(self) -> None:
        ref = date(2026, 12, 14)
        # 2-day older streak, gap, then 3-day active streak ending yesterday
        dates = [
            ref - timedelta(days=10),
            ref - timedelta(days=9),
            ref - timedelta(days=3),
            ref - timedelta(days=2),
            ref - timedelta(days=1),
        ]
        for idx, d in enumerate(dates, start=1):
            ops.add_session(
                self.store,
                topic=f"Session {idx}",
                category="DSA",
                language="Python",
                duration_minutes=30,
                problems_solved=2,
                session_date=d.isoformat(),
            )

        current, longest = ops.calculate_streaks(self.store["sessions"], reference_date=ref)
        self.assertEqual(current, 3)
        self.assertEqual(longest, 3)

        summary = ops.summarize_habits(self.store, reference_date=ref)
        self.assertEqual(summary["total_sessions"], 5)
        self.assertEqual(summary["total_minutes"], 150)
        self.assertEqual(summary["total_problems"], 10)

    def test_goals_and_progress(self) -> None:
        ref = date(2026, 12, 14)
        ops.add_session(
            self.store, "DP", "DSA", "Python", 120, 5, session_date=ref.isoformat()
        )
        goal = ops.add_goal(
            self.store,
            title="Weekly DSA",
            category="DSA",
            target_minutes_per_week=240,
            target_problems_per_week=10,
        )
        progress = ops.compute_goal_progress(self.store, reference_date=ref)
        self.assertEqual(len(progress), 1)
        self.assertEqual(progress[0]["completion_pct"], 50.0)

        ops.update_goal(self.store, goal["id"], active=False)
        self.assertEqual(ops.compute_goal_progress(self.store, reference_date=ref), [])

        ops.delete_goal(self.store, goal["id"])
        self.assertEqual(len(self.store["goals"]), 0)

    def test_load_sample_data(self) -> None:
        count = ops.load_sample_data(self.store, reference_date=date(2026, 12, 14))
        self.assertEqual(count, 6)
        self.assertEqual(len(self.store["sessions"]), 6)
        self.assertEqual(len(self.store["goals"]), 2)


class TestDisplayAndController(unittest.TestCase):
    def test_display_helpers(self) -> None:
        self.assertEqual(display.format_duration(95), "1h 35m")
        self.assertEqual(display.format_duration(120), "2h")
        self.assertEqual(display.format_duration(25), "25m")
        self.assertIn("50.0%", display.make_progress_bar(50.0, width=10))

    def test_menu_controller_end_to_end(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            data_file = Path(tmp) / "data.json"
            report_file = Path(tmp) / "report.txt"
            inputs = iter(
                [
                    "1",  # Add session
                    "Graph Traversal",
                    "DSA",
                    "Python",
                    "60",
                    "3",
                    "LeetCode",
                    "Medium",
                    "2026-12-14",
                    "BFS and DFS",
                    "2",  # View sessions
                    "7",  # Summary
                    "8",  # Export report
                    "0",  # Exit
                ]
            )
            outputs = []
            controller = MenuController(
                data_file=data_file,
                report_file=report_file,
                input_fn=lambda _: next(inputs),
                output_fn=outputs.append,
            )
            controller.run()

            joined = "\n".join(outputs)
            self.assertIn("Added session #1", joined)
            self.assertIn("Graph Traversal", joined)
            self.assertIn("OVERALL CODING HABIT SUMMARY", joined)
            self.assertTrue(data_file.exists())
            self.assertTrue(report_file.exists())
            self.assertIn("Graph Traversal", report_file.read_text(encoding="utf-8"))


if __name__ == "__main__":
    unittest.main()
