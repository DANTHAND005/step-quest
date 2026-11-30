from datetime import date, timedelta

from stepquest import progress

TODAY = date(2026, 11, 29)


def days(*counts):
    return {(TODAY - timedelta(days=len(counts) - 1 - i)).isoformat(): c for i, c in enumerate(counts)}


def test_streak_counts_consecutive_days_that_hit_the_goal():
    assert progress.streaks(days(9000, 9000, 9000), 8000, TODAY) == (3, 3)


def test_streak_survives_when_today_is_not_done_yet():
    assert progress.streaks(days(9000, 9000, 100), 8000, TODAY) == (2, 2)


def test_streak_breaks_after_a_missed_day():
    assert progress.streaks(days(9000, 9000, 100, 100), 8000, TODAY) == (0, 2)


def test_best_streak_remembers_older_runs():
    assert progress.streaks(days(9000, 9000, 9000, 0, 9000), 8000, TODAY) == (1, 3)


def test_level_starts_at_one_and_grows():
    assert progress.level(0) == (1, 0, 2000)
    assert progress.level(2000) == (2, 0, 6000)
    assert progress.level(7999)[0] == 2
    assert progress.level(8000)[0] == 3


def test_goal_must_be_in_range(conn):
    conn.execute("INSERT INTO users (username, pw_hash, api_token) VALUES ('a', 'x', 't')")
    for bad in (999, 50_001):
        try:
            progress.set_goal(conn, 1, bad)
            assert False, "should have raised"
        except ValueError:
            pass
    progress.set_goal(conn, 1, 12_000)
    assert progress.goal(conn, 1) == 12_000


def test_badges_unlock_from_activity(conn):
    conn.execute("INSERT INTO users (username, pw_hash, api_token) VALUES ('a', 'x', 't')")
    for d, s in days(11_000, 11_000, 11_000).items():
        conn.execute("INSERT INTO step_days VALUES (1, ?, ?)", (d, s))
    earned = {b["id"] for b in progress.progress(conn, 1, TODAY)["badges"] if b["earned"]}
    assert earned == {"first_steps", "goal_once", "streak_3", "day_10k"}
