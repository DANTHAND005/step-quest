from datetime import date

from . import crates, progress, steps

QUESTS = {
    "warmup": ("Walk 3,000 steps", 3000, 10),
    "stride": ("Walk 6,000 steps", 6000, 25),
    "goal": ("Hit your daily goal", None, 50),
}

SHOP = {
    "lucky": ("Crate", 50, ()),
    "gold": ("Gold crate", 200, ("common", "uncommon")),
}


def quests(db, user_id, today=None):
    today = today or date.today()
    walked = steps.steps_between(db, user_id, today, today)
    goal = progress.goal(db, user_id)
    claimed = {
        r[0]
        for r in db.execute(
            "SELECT reason FROM ledger WHERE user_id = ? AND date = ?",
            (user_id, today.isoformat()),
        )
    }
    return [
        {
            "id": qid,
            "name": name,
            "target": need or goal,
            "reward": reward,
            "steps": walked,
            "done": walked >= (need or goal),
            "claimed": f"quest:{qid}" in claimed,
        }
        for qid, (name, need, reward) in QUESTS.items()
    ]


def claim(db, user_id, quest_id, today=None):
    today = today or date.today()
    quest = next((q for q in quests(db, user_id, today) if q["id"] == quest_id), None)
    if quest is None:
        raise ValueError("No such quest")
    if quest["claimed"]:
        raise ValueError("Already claimed today")
    if not quest["done"]:
        raise ValueError("Keep walking, this quest isn't finished")
    add(db, user_id, today, f"quest:{quest_id}", quest["reward"])
    return quest["reward"]


def shop():
    return [{"id": i, "name": name, "price": price} for i, (name, price, _) in SHOP.items()]


def buy(db, user_id, product_id, today=None):
    if product_id not in SHOP:
        raise ValueError("No such product")
    name, price, skip = SHOP[product_id]
    if steps.summary(db, user_id)["coins"] < price:
        raise ValueError(f"You need {price} coins for a {name.lower()}")
    add(db, user_id, today or date.today(), f"buy:{product_id}", -price)
    return crates.roll(db, user_id, skip)


def add(db, user_id, day, reason, coins):
    db.execute(
        "INSERT INTO ledger (user_id, date, reason, coins) VALUES (?, ?, ?, ?)",
        (user_id, day.isoformat(), reason, coins),
    )
