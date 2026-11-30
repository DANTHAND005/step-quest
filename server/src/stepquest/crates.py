import random

STARTERS = ("blob", "cat", "bear", "bunny", "frog")

RARITIES = {
    "common": (60, 5, "blob mouse chick bunny frog cat piglet bee fox raccoon".split()),
    "uncommon": (25, 10, "bear owl penguin koala lion robot imp ghost dino alien".split()),
    "rare": (10, 25, "panda wizard pirate crystal king".split()),
    "epic": (4, 60, "unicorn dragon golden".split()),
    "legendary": (1.2, 150, "phoenix angel".split()),
    "mythic": (0.3, 400, ["cosmic"]),
}
ITEMS = {item: rarity for rarity, (_, _, items) in RARITIES.items() for item in items}

def migrate_items(db):
    for row in db.execute("SELECT id, item, rarity FROM finds").fetchall():
        if row["item"] not in ITEMS:
            pool = RARITIES[row["rarity"]][2]
            db.execute("UPDATE finds SET item = ? WHERE id = ?", (pool[row["id"] % len(pool)], row["id"]))
    db.execute(
        "DELETE FROM avatars WHERE item NOT IN (?, ?, ?, ?, ?) AND NOT EXISTS "
        "(SELECT 1 FROM finds WHERE finds.user_id = avatars.user_id AND finds.item = avatars.item)",
        STARTERS,
    )


def opened(db, user_id):
    return db.execute(
        """SELECT (SELECT COUNT(*) FROM finds WHERE user_id = :u)
                - (SELECT COUNT(*) FROM ledger WHERE user_id = :u AND reason LIKE 'buy:%')""",
        {"u": user_id},
    ).fetchone()[0]


def available(db, user_id, total_steps):
    return total_steps // 1000 - opened(db, user_id)


def bonus_coins(db, user_id):
    rows = db.execute(
        "SELECT rarity, COUNT(*) FROM finds WHERE user_id = ? GROUP BY rarity", (user_id,)
    )
    return sum(RARITIES[rarity][1] * n for rarity, n in rows)


def roll(db, user_id, skip=()):
    kinds = [k for k in RARITIES if k not in skip]
    rarity = random.choices(kinds, [RARITIES[k][0] for k in kinds])[0]
    item = random.choice([i for i in RARITIES[rarity][2] if i not in STARTERS] or RARITIES[rarity][2])
    db.execute("INSERT INTO finds (user_id, item, rarity) VALUES (?, ?, ?)", (user_id, item, rarity))
    return {"item": item, "rarity": rarity, "bonus": RARITIES[rarity][1]}


def collection(db, user_id):
    owned = dict(db.execute(
        "SELECT item, COUNT(*) FROM finds WHERE user_id = ? GROUP BY item", (user_id,)
    ).fetchall())
    return {
        "items": [
            {"item": i, "rarity": r, "count": owned.get(i, 0), "owned": i in STARTERS or i in owned}
            for i, r in ITEMS.items()
        ],
        "equipped": equipped(db, user_id),
    }


def equipped(db, user_id):
    row = db.execute("SELECT item FROM avatars WHERE user_id = ?", (user_id,)).fetchone()
    return row["item"] if row else None


def equip(db, user_id, item):
    if item not in STARTERS and not db.execute(
        "SELECT 1 FROM finds WHERE user_id = ? AND item = ?", (user_id, item)
    ).fetchone():
        raise ValueError("You don't own that item yet")
    db.execute(
        """INSERT INTO avatars (user_id, item) VALUES (?, ?)
           ON CONFLICT (user_id) DO UPDATE SET item = excluded.item""",
        (user_id, item),
    )
