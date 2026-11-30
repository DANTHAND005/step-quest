from datetime import date, timedelta

from stepquest import history

TODAY = date(2026, 11, 29)


def add_days(conn, steps_by_age):
    conn.execute("INSERT INTO users (username, pw_hash, api_token) VALUES ('a', 'x', 't')")
    for age, steps in steps_by_age.items():
        conn.execute("INSERT INTO step_days VALUES (1, ?, ?)", ((TODAY - timedelta(days=age)).isoformat(), steps))


def test_empty_history_is_all_zeros(conn):
    add_days(conn, {})
    h = history.history(conn, 1, TODAY)
    assert len(h["days"]) == 30 and all(d["steps"] == 0 for d in h["days"])
    assert (h["best_day"]["steps"], h["best_week"], h["average"]) == (0, 0, 0)


def test_days_run_oldest_to_today_with_gaps_filled(conn):
    add_days(conn, {0: 5000, 2: 3000})
    days = history.history(conn, 1, TODAY)["days"]
    assert days[-1] == {"date": TODAY.isoformat(), "steps": 5000}
    assert [d["steps"] for d in days[-3:]] == [3000, 0, 5000]


def test_bests_and_week_totals(conn):
    add_days(conn, {0: 5000, 1: 3000, 10: 9000})
    h = history.history(conn, 1, TODAY)
    assert h["best_day"] == {"date": (TODAY - timedelta(days=10)).isoformat(), "steps": 9000}
    assert h["best_week"] == 9000
    assert (h["this_week"], h["last_week"]) == (8000, 9000)
    assert (h["total"], h["active_days"], h["average"]) == (17000, 3, 5666)
