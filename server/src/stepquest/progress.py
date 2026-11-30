from datetime import date, timedelta
from math import isqrt

DEFAULT_GOAL = 8000

BADGES = [
    ("first_steps", "First steps", "Log your first steps", lambda s: s["total"] > 0),
    ("goal_once", "Goal getter", "Hit your daily goal once", lambda s: s["best_streak"] >= 1),
    ("streak_3", "On fire", "Hit your goal 3 days in a row", lambda s: s["best_streak"] >= 3),
    ("streak_7", "Week warrior", "Hit your goal 7 days in a row", lambda s: s["best_streak"] >= 7),
    ("streak_30", "Legend", "Hit your goal 30 days in a row", lambda s: s["best_streak"] >= 30),
    ("day_10k", "10K day", "Walk 10,000 steps in one day", lambda s: s["best_day"] >= 10_000),
    ("total_50k", "Trail blazer", "Walk 50,000 steps in total", lambda s: s["total"] >= 50_000),
    ("total_250k", "Mountain goat", "Walk 250,000 steps in total", lambda s: s["total"] >= 250_000),
    ("collector", "Collector", "Find 10 different items", lambda s: s["items"] >= 10),
    ("lucky", "Lucky", "Find a legendary or mythic item", lambda s: s["lucky"]),
]


def goal(db, user_id):
    row = db.execute("SELECT goal FROM profiles WHERE user_id = ?", (user_id,)).fetchone()
    return row["goal"] if row else DEFAULT_GOAL


def set_goal(db, user_id, steps):
    if not 1000 <= steps <= 50_000:
        raise ValueError("Pick a goal between 1,000 and 50,000 steps")
    db.execute(
        """INSERT INTO profiles (user_id, goal) VALUES (?, ?)
           ON CONFLICT (user_id) DO UPDATE SET goal = excluded.goal""",
        (user_id, steps),
    )


def streaks(days, goal_steps, today):
    hit = sorted(date.fromisoformat(d) for d, s in days.items() if s >= goal_steps)
    best = run = 0
    for i, d in enumerate(hit):
        run = run + 1 if i and d - hit[i - 1] == timedelta(days=1) else 1
        best = max(best, run)
    hit = set(hit)
    day = today if today in hit else today - timedelta(days=1)
    current = 0
    while day in hit:
        current += 1
        day -= timedelta(days=1)
    return current, best


def level(total_steps):
    n = isqrt(total_steps // 2000) + 1
    floor = 2000 * (n - 1) ** 2
    return n, total_steps - floor, 2000 * n**2 - floor


def stats(db, user_id, days, best_streak):
    items = db.execute(
        "SELECT item, rarity FROM finds WHERE user_id = ? GROUP BY item", (user_id,)
    ).fetchall()
    return {
        "total": sum(days.values()),
        "best_day": max(days.values(), default=0),
        "best_streak": best_streak,
        "items": len(items),
        "lucky": any(r["rarity"] in ("legendary", "mythic") for r in items),
    }


def progress(db, user_id, today=None):
    today = today or date.today()
    days = dict(db.execute("SELECT date, steps FROM step_days WHERE user_id = ?", (user_id,)).fetchall())
    my_goal = goal(db, user_id)
    current, best = streaks(days, my_goal, today)
    lvl, into, needs = level(sum(days.values()))
    s = stats(db, user_id, days, best)
    return {
        "goal": my_goal,
        "streak": current,
        "best_streak": best,
        "level": lvl,
        "level_steps": into,
        "level_needs": needs,
        "badges": [
            {"id": i, "name": n, "about": a, "earned": bool(test(s))}
            for i, n, a, test in BADGES
        ],
    }
