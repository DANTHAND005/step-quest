COLORS = [
    "#2DB55D", "#2F80ED", "#8E44AD", "#E91E63",
    "#FB8C00", "#00A896", "#E53935", "#5C6BC0",
]


def get(db, user_id):
    row = db.execute(
        """SELECT u.username, p.display_name, p.color, p.bio FROM users u
           LEFT JOIN profiles p ON p.user_id = u.id WHERE u.id = ?""",
        (user_id,),
    ).fetchone()
    return {
        "username": row["username"],
        "name": row["display_name"] or row["username"],
        "display_name": row["display_name"] or "",
        "color": row["color"] or COLORS[0],
        "bio": row["bio"] or "",
    }


def save(db, user_id, display_name, color, bio):
    display_name, bio = display_name.strip(), bio.strip()
    if len(display_name) > 20:
        raise ValueError("Name can be up to 20 characters")
    if len(bio) > 60:
        raise ValueError("Bio can be up to 60 characters")
    if color not in COLORS:
        raise ValueError("Pick one of the theme colors")
    db.execute(
        """INSERT INTO profiles (user_id, display_name, color, bio) VALUES (?, ?, ?, ?)
           ON CONFLICT (user_id) DO UPDATE SET
               display_name = excluded.display_name, color = excluded.color, bio = excluded.bio""",
        (user_id, display_name or None, color, bio or None),
    )
