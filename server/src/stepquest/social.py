from . import crates, profile, progress, steps
from .steps import date_range


def send_request(db, me, username):
    friend = db.execute("SELECT id FROM users WHERE username = ?", (username,)).fetchone()
    if not friend:
        raise ValueError("No user with that name")
    if friend["id"] == me:
        raise ValueError("You can't add yourself")

    existing = db.execute(
        "SELECT status FROM friends WHERE user_id = ? AND friend_id = ?", (me, friend["id"])
    ).fetchone()
    if existing:
        raise ValueError("Already friends" if existing["status"] == "accepted" else "Request already sent")

    if is_pending(db, friend["id"], me):
        accept(db, me, friend["id"])
        return
    db.execute(
        "INSERT INTO friends (user_id, friend_id, status) VALUES (?, ?, 'pending')",
        (me, friend["id"]),
    )


def is_pending(db, from_id, to_id):
    return db.execute(
        "SELECT 1 FROM friends WHERE user_id = ? AND friend_id = ? AND status = 'pending'",
        (from_id, to_id),
    ).fetchone() is not None


def is_friend(db, me, other):
    return db.execute(
        "SELECT 1 FROM friends WHERE user_id = ? AND friend_id = ? AND status = 'accepted'",
        (me, other),
    ).fetchone() is not None


def accept(db, me, from_id):
    if not is_pending(db, from_id, me):
        raise ValueError("No request from that user")
    db.execute(
        "UPDATE friends SET status = 'accepted' WHERE user_id = ? AND friend_id = ?",
        (from_id, me),
    )
    db.execute(
        "INSERT INTO friends (user_id, friend_id, status) VALUES (?, ?, 'accepted')",
        (me, from_id),
    )


PEOPLE = """SELECT u.id, u.username, COALESCE(p.display_name, u.username) AS name, p.bio,
                   a.item AS avatar FROM friends f
            JOIN users u ON u.id = f.{other} LEFT JOIN avatars a ON a.user_id = u.id
            LEFT JOIN profiles p ON p.user_id = u.id
            WHERE f.{mine} = ? AND f.status = ? ORDER BY u.username"""


def people(db, me, mine, other, status):
    return [dict(r) for r in db.execute(PEOPLE.format(mine=mine, other=other), (me, status))]


def friends(db, me):
    return people(db, me, "user_id", "friend_id", "accepted")


def incoming_requests(db, me):
    return people(db, me, "friend_id", "user_id", "pending")


def leaderboard(db, me, range_name="week", today=None):
    start, end = date_range(range_name, today)
    rows = db.execute(
        """SELECT u.username, COALESCE(p.display_name, u.username) AS name, p.bio,
                  a.item AS avatar, COALESCE(SUM(s.steps), 0) AS steps
           FROM users u
           LEFT JOIN avatars a ON a.user_id = u.id
           LEFT JOIN profiles p ON p.user_id = u.id
           LEFT JOIN step_days s ON s.user_id = u.id AND s.date BETWEEN ? AND ?
           WHERE u.id = ?
              OR u.id IN (SELECT friend_id FROM friends WHERE user_id = ? AND status = 'accepted')
           GROUP BY u.id
           ORDER BY steps DESC, u.username""",
        (start.isoformat(), end.isoformat(), me, me),
    )
    return [dict(r) for r in rows]


def friend_stats(db, me, username, today=None):
    row = db.execute("SELECT id FROM users WHERE username = ?", (username,)).fetchone()
    if not row or (row["id"] != me and not is_friend(db, me, row["id"])):
        raise ValueError("You can only see stats for friends")
    uid = row["id"]
    summary = steps.summary(db, uid, today)
    return {
        **profile.get(db, uid),
        "avatar": crates.equipped(db, uid),
        "today": summary["today"],
        "week": summary["week"],
        "total": summary["total"],
        "progress": progress.progress(db, uid, today),
        "characters": crates.collection(db, uid)["items"],
    }
