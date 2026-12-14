"""Core Operations module for CodeWhiz – Coding Habit Monitor.

Implements entity management (add, update, delete), categorization,
filtering, streak calculation, goal tracking, and summary reports using
Python lists, dictionaries, and loops.
"""

from datetime import date, datetime, timedelta
from typing import Any, Dict, List, Optional, Tuple

CATEGORIES: List[str] = [
    "DSA",
    "Project",
    "Learning",
    "Debugging",
    "Competitive",
    "System Design",
    "Other",
]

DIFFICULTIES: List[str] = ["Easy", "Medium", "Hard", "Mixed"]


def parse_date(date_str: str) -> date:
    """Parse a YYYY-MM-DD date string into a datetime.date object."""
    try:
        return datetime.strptime(date_str.strip(), "%Y-%m-%d").date()
    except ValueError as exc:
        raise ValueError(f"Invalid date '{date_str}'. Expected YYYY-MM-DD.") from exc


def normalize_category(category: str) -> str:
    """Normalize category name against known categories or return title-cased value."""
    cleaned = category.strip()
    if not cleaned:
        return "Other"
    for known in CATEGORIES:
        if cleaned.lower() == known.lower():
            return known
    return cleaned.title()


def _validate_positive_int(value: int, field_name: str, allow_zero: bool = False) -> int:
    """Ensure an integer field is within valid bounds."""
    if not isinstance(value, int) or isinstance(value, bool):
        raise ValueError(f"{field_name} must be an integer.")
    if allow_zero and value < 0:
        raise ValueError(f"{field_name} cannot be negative.")
    if not allow_zero and value <= 0:
        raise ValueError(f"{field_name} must be greater than zero.")
    return value


def add_session(
    store: Dict[str, Any],
    topic: str,
    category: str,
    language: str,
    duration_minutes: int,
    problems_solved: int = 0,
    platform: str = "Local IDE",
    difficulty: str = "Mixed",
    session_date: Optional[str] = None,
    notes: str = "",
) -> Dict[str, Any]:
    """Add a new coding habit session to the store and return it."""
    cleaned_topic = topic.strip()
    if not cleaned_topic:
        raise ValueError("Topic / task cannot be empty.")

    cleaned_language = language.strip()
    if not cleaned_language:
        raise ValueError("Programming language cannot be empty.")

    duration = _validate_positive_int(duration_minutes, "Duration (minutes)")
    problems = _validate_positive_int(problems_solved, "Problems solved", allow_zero=True)
    date_value = parse_date(session_date).isoformat() if session_date else date.today().isoformat()

    session_id = store["next_session_id"]
    store["next_session_id"] += 1

    session: Dict[str, Any] = {
        "id": session_id,
        "date": date_value,
        "topic": cleaned_topic,
        "category": normalize_category(category),
        "language": cleaned_language,
        "platform": platform.strip() or "Local IDE",
        "duration_minutes": duration,
        "problems_solved": problems,
        "difficulty": difficulty.strip().title() or "Mixed",
        "notes": notes.strip(),
    }
    store["sessions"].append(session)
    return session


def get_session_by_id(store: Dict[str, Any], session_id: int) -> Optional[Dict[str, Any]]:
    """Find and return a session dictionary by its ID, or None if not found."""
    for session in store["sessions"]:
        if session.get("id") == session_id:
            return session
    return None


def update_session(
    store: Dict[str, Any],
    session_id: int,
    **updates: Any,
) -> Dict[str, Any]:
    """Update fields of an existing coding session by ID."""
    session = get_session_by_id(store, session_id)
    if session is None:
        raise KeyError(f"Session with ID {session_id} not found.")

    if "topic" in updates and updates["topic"] is not None:
        topic_val = str(updates["topic"]).strip()
        if not topic_val:
            raise ValueError("Topic / task cannot be empty.")
        session["topic"] = topic_val

    if "category" in updates and updates["category"] is not None:
        session["category"] = normalize_category(str(updates["category"]))

    if "language" in updates and updates["language"] is not None:
        lang_val = str(updates["language"]).strip()
        if not lang_val:
            raise ValueError("Programming language cannot be empty.")
        session["language"] = lang_val

    if "platform" in updates and updates["platform"] is not None:
        session["platform"] = str(updates["platform"]).strip() or "Local IDE"

    if "duration_minutes" in updates and updates["duration_minutes"] is not None:
        session["duration_minutes"] = _validate_positive_int(
            int(updates["duration_minutes"]), "Duration (minutes)"
        )

    if "problems_solved" in updates and updates["problems_solved"] is not None:
        session["problems_solved"] = _validate_positive_int(
            int(updates["problems_solved"]), "Problems solved", allow_zero=True
        )

    if "difficulty" in updates and updates["difficulty"] is not None:
        session["difficulty"] = str(updates["difficulty"]).strip().title() or "Mixed"

    if "date" in updates and updates["date"] is not None:
        session["date"] = parse_date(str(updates["date"])).isoformat()

    if "notes" in updates and updates["notes"] is not None:
        session["notes"] = str(updates["notes"]).strip()

    return session


def delete_session(store: Dict[str, Any], session_id: int) -> Dict[str, Any]:
    """Delete a coding session by ID and return the removed record."""
    sessions = store["sessions"]
    for index, session in enumerate(sessions):
        if session.get("id") == session_id:
            return sessions.pop(index)
    raise KeyError(f"Session with ID {session_id} not found.")


def filter_sessions(
    sessions: List[Dict[str, Any]],
    category: Optional[str] = None,
    language: Optional[str] = None,
    platform: Optional[str] = None,
    date_from: Optional[str] = None,
    date_to: Optional[str] = None,
    keyword: Optional[str] = None,
) -> List[Dict[str, Any]]:
    """Filter coding sessions by category, language, platform, date range, or keyword."""
    start_date = parse_date(date_from) if date_from else None
    end_date = parse_date(date_to) if date_to else None
    cat_filter = category.strip().lower() if category else None
    lang_filter = language.strip().lower() if language else None
    plat_filter = platform.strip().lower() if platform else None
    kw_filter = keyword.strip().lower() if keyword else None

    results: List[Dict[str, Any]] = []
    for session in sessions:
        if cat_filter and session.get("category", "").lower() != cat_filter:
            continue
        if lang_filter and session.get("language", "").lower() != lang_filter:
            continue
        if plat_filter and plat_filter not in session.get("platform", "").lower():
            continue
        if start_date or end_date:
            s_date = parse_date(session["date"])
            if start_date and s_date < start_date:
                continue
            if end_date and s_date > end_date:
                continue
        if kw_filter:
            haystack = " ".join(
                [
                    session.get("topic", ""),
                    session.get("notes", ""),
                    session.get("language", ""),
                    session.get("platform", ""),
                    session.get("category", ""),
                ]
            ).lower()
            if kw_filter not in haystack:
                continue
        results.append(session)

    return sorted(results, key=lambda item: (item.get("date", ""), item.get("id", 0)), reverse=True)


def add_goal(
    store: Dict[str, Any],
    title: str,
    category: str = "All",
    target_minutes_per_week: int = 300,
    target_problems_per_week: int = 0,
) -> Dict[str, Any]:
    """Create a weekly coding habit goal."""
    cleaned_title = title.strip()
    if not cleaned_title:
        raise ValueError("Goal title cannot be empty.")

    target_mins = _validate_positive_int(
        target_minutes_per_week, "Target minutes per week", allow_zero=True
    )
    target_probs = _validate_positive_int(
        target_problems_per_week, "Target problems per week", allow_zero=True
    )
    if target_mins == 0 and target_probs == 0:
        raise ValueError("Specify at least one non-zero weekly target (minutes or problems).")

    goal_category = "All" if category.strip().lower() in ("", "all") else normalize_category(category)

    goal_id = store["next_goal_id"]
    store["next_goal_id"] += 1

    goal: Dict[str, Any] = {
        "id": goal_id,
        "title": cleaned_title,
        "category": goal_category,
        "target_minutes_per_week": target_mins,
        "target_problems_per_week": target_probs,
        "active": True,
    }
    store["goals"].append(goal)
    return goal


def get_goal_by_id(store: Dict[str, Any], goal_id: int) -> Optional[Dict[str, Any]]:
    """Find and return a goal dictionary by its ID, or None if not found."""
    for goal in store["goals"]:
        if goal.get("id") == goal_id:
            return goal
    return None


def update_goal(store: Dict[str, Any], goal_id: int, **updates: Any) -> Dict[str, Any]:
    """Update fields of an existing goal by ID."""
    goal = get_goal_by_id(store, goal_id)
    if goal is None:
        raise KeyError(f"Goal with ID {goal_id} not found.")

    if "title" in updates and updates["title"] is not None:
        cleaned = str(updates["title"]).strip()
        if not cleaned:
            raise ValueError("Goal title cannot be empty.")
        goal["title"] = cleaned

    if "category" in updates and updates["category"] is not None:
        raw_cat = str(updates["category"]).strip()
        goal["category"] = "All" if raw_cat.lower() in ("", "all") else normalize_category(raw_cat)

    if "target_minutes_per_week" in updates and updates["target_minutes_per_week"] is not None:
        goal["target_minutes_per_week"] = _validate_positive_int(
            int(updates["target_minutes_per_week"]), "Target minutes per week", allow_zero=True
        )

    if "target_problems_per_week" in updates and updates["target_problems_per_week"] is not None:
        goal["target_problems_per_week"] = _validate_positive_int(
            int(updates["target_problems_per_week"]), "Target problems per week", allow_zero=True
        )

    if "active" in updates and updates["active"] is not None:
        goal["active"] = bool(updates["active"])

    return goal


def delete_goal(store: Dict[str, Any], goal_id: int) -> Dict[str, Any]:
    """Delete a goal by ID and return the removed record."""
    goals = store["goals"]
    for index, goal in enumerate(goals):
        if goal.get("id") == goal_id:
            return goals.pop(index)
    raise KeyError(f"Goal with ID {goal_id} not found.")


def calculate_streaks(
    sessions: List[Dict[str, Any]],
    reference_date: Optional[date] = None,
) -> Tuple[int, int]:
    """Return (current_streak_days, longest_streak_days) from session dates."""
    if not sessions:
        return 0, 0

    unique_dates = sorted({parse_date(s["date"]) for s in sessions})
    longest = 1
    run = 1
    for idx in range(1, len(unique_dates)):
        if unique_dates[idx] - unique_dates[idx - 1] == timedelta(days=1):
            run += 1
            if run > longest:
                longest = run
        else:
            run = 1

    ref = reference_date or date.today()
    date_set = set(unique_dates)
    anchor = ref if ref in date_set else (ref - timedelta(days=1) if (ref - timedelta(days=1)) in date_set else None)

    current = 0
    while anchor is not None and anchor in date_set:
        current += 1
        anchor -= timedelta(days=1)

    return current, longest


def compute_goal_progress(
    store: Dict[str, Any],
    reference_date: Optional[date] = None,
) -> List[Dict[str, Any]]:
    """Calculate rolling 7-day progress for each active goal."""
    ref = reference_date or date.today()
    window_start = ref - timedelta(days=6)
    recent_sessions = [
        s
        for s in store["sessions"]
        if window_start <= parse_date(s["date"]) <= ref
    ]

    progress_list: List[Dict[str, Any]] = []
    for goal in store["goals"]:
        if not goal.get("active", True):
            continue

        goal_cat = goal.get("category", "All")
        matching = [
            s
            for s in recent_sessions
            if goal_cat == "All" or s.get("category", "").lower() == goal_cat.lower()
        ]
        actual_minutes = sum(s.get("duration_minutes", 0) for s in matching)
        actual_problems = sum(s.get("problems_solved", 0) for s in matching)

        target_minutes = goal.get("target_minutes_per_week", 0)
        target_problems = goal.get("target_problems_per_week", 0)

        ratios: List[float] = []
        if target_minutes > 0:
            ratios.append(min(100.0, (actual_minutes / target_minutes) * 100.0))
        if target_problems > 0:
            ratios.append(min(100.0, (actual_problems / target_problems) * 100.0))

        completion_pct = round(sum(ratios) / len(ratios), 1) if ratios else 0.0
        progress_list.append(
            {
                "goal": goal,
                "actual_minutes": actual_minutes,
                "actual_problems": actual_problems,
                "completion_pct": completion_pct,
                "window_start": window_start.isoformat(),
                "window_end": ref.isoformat(),
            }
        )
    return progress_list


def _group_stats(sessions: List[Dict[str, Any]], key_name: str) -> Dict[str, Dict[str, Any]]:
    """Aggregate session count, minutes, and problems grouped by a dictionary field."""
    grouped: Dict[str, Dict[str, Any]] = {}
    for session in sessions:
        group_key = str(session.get(key_name) or "Unknown")
        if group_key not in grouped:
            grouped[group_key] = {"sessions": 0, "minutes": 0, "problems": 0}
        grouped[group_key]["sessions"] += 1
        grouped[group_key]["minutes"] += int(session.get("duration_minutes", 0))
        grouped[group_key]["problems"] += int(session.get("problems_solved", 0))

    return dict(
        sorted(grouped.items(), key=lambda item: item[1]["minutes"], reverse=True)
    )


def summarize_habits(
    store: Dict[str, Any],
    reference_date: Optional[date] = None,
) -> Dict[str, Any]:
    """Generate comprehensive coding habit statistics and breakdowns."""
    sessions = store["sessions"]
    total_sessions = len(sessions)
    total_minutes = sum(int(s.get("duration_minutes", 0)) for s in sessions)
    total_problems = sum(int(s.get("problems_solved", 0)) for s in sessions)
    active_days = len({s.get("date") for s in sessions if s.get("date")})
    avg_minutes = round(total_minutes / total_sessions, 1) if total_sessions else 0.0

    current_streak, longest_streak = calculate_streaks(sessions, reference_date=reference_date)
    by_category = _group_stats(sessions, "category")
    by_language = _group_stats(sessions, "language")
    by_platform = _group_stats(sessions, "platform")

    return {
        "total_sessions": total_sessions,
        "total_minutes": total_minutes,
        "total_hours": round(total_minutes / 60.0, 2),
        "total_problems": total_problems,
        "active_days": active_days,
        "avg_minutes": avg_minutes,
        "current_streak": current_streak,
        "longest_streak": longest_streak,
        "by_category": by_category,
        "by_language": by_language,
        "by_platform": by_platform,
        "goal_progress": compute_goal_progress(store, reference_date=reference_date),
    }


def load_sample_data(store: Dict[str, Any], reference_date: Optional[date] = None) -> int:
    """Populate realistic sample coding sessions and goals for demonstration.

    Returns the number of sessions added.
    """
    ref = reference_date or date.today()
    samples = [
        ("Binary Search & Sliding Window", "DSA", "Python", 75, 5, "LeetCode", "Medium", 0, "Focused on boundary conditions"),
        ("REST API Auth & File Storage", "Project", "Python", 90, 0, "VS Code", "Medium", 1, "Built modular JSON persistence"),
        ("Dynamic Programming: Knapsack", "DSA", "Python", 60, 3, "HackerRank", "Hard", 2, "Reviewed memoization vs tabulation"),
        ("Decorators & Generators Deep Dive", "Learning", "Python", 45, 2, "Local IDE", "Easy", 3, "Practiced custom iterator classes"),
        ("SQL Indexing & Query Optimization", "System Design", "SQL", 50, 0, "PostgreSQL", "Medium", 4, "Analyzed EXPLAIN plans"),
        ("Weekly Contest Practice", "Competitive", "C++", 80, 4, "Codeforces", "Hard", 5, "Solved A-D within time limit"),
    ]

    for topic, cat, lang, mins, probs, plat, diff, days_ago, notes in samples:
        session_day = (ref - timedelta(days=days_ago)).isoformat()
        add_session(
            store,
            topic=topic,
            category=cat,
            language=lang,
            duration_minutes=mins,
            problems_solved=probs,
            platform=plat,
            difficulty=diff,
            session_date=session_day,
            notes=notes,
        )

    if not store["goals"]:
        add_goal(store, "Weekly DSA Mastery", category="DSA", target_minutes_per_week=240, target_problems_per_week=10)
        add_goal(store, "Consistent Daily Coding", category="All", target_minutes_per_week=360, target_problems_per_week=0)

    return len(samples)
