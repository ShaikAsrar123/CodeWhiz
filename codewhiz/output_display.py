"""Output Display module for CodeWhiz – Coding Habit Monitor.

Formats menus, tables, progress bars, and habit summary reports for
console display and plain-text file export.
"""

from typing import Any, Dict, List


def format_duration(minutes: int) -> str:
    """Format minutes into a compact human-readable duration (e.g., 1h 30m)."""
    hours, mins = divmod(int(minutes), 60)
    if hours and mins:
        return f"{hours}h {mins}m"
    if hours:
        return f"{hours}h"
    return f"{mins}m"


def make_progress_bar(percentage: float, width: int = 20) -> str:
    """Create an ASCII progress bar string for a percentage (0-100)."""
    clamped = max(0.0, min(100.0, percentage))
    filled = int(round((clamped / 100.0) * width))
    empty = width - filled
    return f"[{'#' * filled}{'-' * empty}] {clamped:5.1f}%"


def _truncate(text: str, max_len: int) -> str:
    """Truncate text neatly with ellipsis when exceeding max_len."""
    if len(text) <= max_len:
        return text
    if max_len <= 3:
        return text[:max_len]
    return text[: max_len - 3] + "..."


def render_banner() -> str:
    """Return the main application header banner."""
    border = "=" * 68
    return (
        f"{border}\n"
        f"{'CODEWHIZ - CODING HABIT MONITOR':^68}\n"
        f"{'Track | Categorize | Analyze | Build Streaks':^68}\n"
        f"{border}"
    )


def render_main_menu() -> str:
    """Return the main interactive menu text."""
    return (
        "\n--- Main Menu ---\n"
        "  1. Add Coding Session\n"
        "  2. View All Coding Sessions\n"
        "  3. Update Coding Session\n"
        "  4. Delete Coding Session\n"
        "  5. Filter & Search Sessions\n"
        "  6. Manage Weekly Goals\n"
        "  7. View Habit Summary & Analytics\n"
        "  8. Export Summary Report (.txt)\n"
        "  9. Load Sample Demo Data\n"
        "  0. Exit\n"
    )


def render_sessions_table(sessions: List[Dict[str, Any]], title: str = "Coding Habit Sessions") -> str:
    """Format a list of coding sessions into an aligned console table."""
    if not sessions:
        return f"\n{title}: No coding sessions recorded yet."

    header = (
        f"{'ID':>3} | {'Date':<10} | {'Category':<13} | {'Lang':<10} | "
        f"{'Time':>7} | {'Probs':>5} | {'Platform':<11} | {'Topic'}"
    )
    divider = "-" * len(header)
    lines = [f"\n{title} ({len(sessions)} total)", divider, header, divider]

    for s in sessions:
        lines.append(
            f"{s.get('id', 0):>3} | "
            f"{str(s.get('date', '')):<10} | "
            f"{_truncate(str(s.get('category', '')), 13):<13} | "
            f"{_truncate(str(s.get('language', '')), 10):<10} | "
            f"{format_duration(int(s.get('duration_minutes', 0))):>7} | "
            f"{int(s.get('problems_solved', 0)):>5} | "
            f"{_truncate(str(s.get('platform', '')), 11):<11} | "
            f"{_truncate(str(s.get('topic', '')), 30)}"
        )

    lines.append(divider)
    return "\n".join(lines)


def render_goals_table(goals: List[Dict[str, Any]]) -> str:
    """Format goals list into a readable table."""
    if not goals:
        return "\nWeekly Goals: No goals configured yet."

    header = f"{'ID':>3} | {'Status':<8} | {'Category':<13} | {'Target Mins':>11} | {'Target Probs':>12} | {'Title'}"
    divider = "-" * len(header)
    lines = [f"\nWeekly Coding Goals ({len(goals)} total)", divider, header, divider]

    for g in goals:
        status = "Active" if g.get("active", True) else "Paused"
        lines.append(
            f"{g.get('id', 0):>3} | "
            f"{status:<8} | "
            f"{_truncate(str(g.get('category', 'All')), 13):<13} | "
            f"{int(g.get('target_minutes_per_week', 0)):>11} | "
            f"{int(g.get('target_problems_per_week', 0)):>12} | "
            f"{_truncate(str(g.get('title', '')), 32)}"
        )
    lines.append(divider)
    return "\n".join(lines)


def render_summary_report(summary: Dict[str, Any]) -> str:
    """Render a full coding habit analytics and goal progress report."""
    lines = [
        render_banner(),
        "",
        "OVERALL CODING HABIT SUMMARY",
        "-" * 40,
        f"  Total Sessions      : {summary['total_sessions']}",
        f"  Active Coding Days  : {summary['active_days']}",
        f"  Total Coding Time   : {format_duration(summary['total_minutes'])} ({summary['total_hours']} hrs)",
        f"  Average Session     : {summary['avg_minutes']} mins",
        f"  Problems Solved     : {summary['total_problems']}",
        f"  Current Streak      : {summary['current_streak']} day(s)",
        f"  Longest Streak      : {summary['longest_streak']} day(s)",
    ]

    total_mins = summary["total_minutes"] or 1

    if summary["by_category"]:
        lines.extend(["", "CATEGORY BREAKDOWN", "-" * 68])
        for category, stats in summary["by_category"].items():
            pct = (stats["minutes"] / total_mins) * 100.0
            bar = make_progress_bar(pct, width=16)
            lines.append(
                f"  {category:<14} {bar} | {stats['sessions']:>2} sess | "
                f"{format_duration(stats['minutes']):>7} | {stats['problems']:>3} probs"
            )

    if summary["by_language"]:
        lines.extend(["", "LANGUAGE BREAKDOWN", "-" * 68])
        for language, stats in summary["by_language"].items():
            pct = (stats["minutes"] / total_mins) * 100.0
            bar = make_progress_bar(pct, width=16)
            lines.append(
                f"  {language:<14} {bar} | {stats['sessions']:>2} sess | "
                f"{format_duration(stats['minutes']):>7} | {stats['problems']:>3} probs"
            )

    if summary["goal_progress"]:
        lines.extend(["", "WEEKLY GOAL PROGRESS (LAST 7 DAYS)", "-" * 68])
        for item in summary["goal_progress"]:
            goal = item["goal"]
            bar = make_progress_bar(item["completion_pct"], width=18)
            lines.append(f"  [{goal['id']}] {goal['title']} ({goal['category']}) -> {bar}")
            if goal["target_minutes_per_week"] > 0:
                lines.append(
                    f"      Time     : {item['actual_minutes']} / {goal['target_minutes_per_week']} mins"
                )
            if goal["target_problems_per_week"] > 0:
                lines.append(
                    f"      Problems : {item['actual_problems']} / {goal['target_problems_per_week']}"
                )

    return "\n".join(lines)
