from datetime import date, timedelta


def history(db, user_id, today=None, days=30):
    today = today or date.today()
    rows = dict(db.execute("SELECT date, steps FROM step_days WHERE user_id = ?", (user_id,)).fetchall())

    def on(d):
        return rows.get(d.isoformat(), 0)

    def week_ending(d):
        return sum(on(d - timedelta(days=i)) for i in range(7))

    best_date, best_steps = max(rows.items(), key=lambda kv: kv[1], default=(None, 0))
    active = [s for s in rows.values() if s > 0]
    return {
        "days": [
            {"date": (d := today - timedelta(days=i)).isoformat(), "steps": on(d)}
            for i in range(days - 1, -1, -1)
        ],
        "best_day": {"date": best_date, "steps": best_steps},
        "best_week": max((week_ending(date.fromisoformat(d)) for d in rows), default=0),
        "total": sum(rows.values()),
        "active_days": len(active),
        "average": sum(active) // len(active) if active else 0,
        "this_week": week_ending(today),
        "last_week": week_ending(today - timedelta(days=7)),
    }
