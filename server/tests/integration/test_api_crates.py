from stepquest.crates import ITEMS, RARITIES, STARTERS


def walk(client, headers, steps):
    client.post("/steps/today", json={"steps": steps}, headers=headers)


def test_each_1000_steps_pays_a_crate_worth_of_coins(client, make_user):
    dan = make_user("dan")
    walk(client, dan, 999)
    assert client.get("/me", headers=dan).json()["coins"] == 0
    walk(client, dan, 2500)
    assert client.get("/me", headers=dan).json()["coins"] == 20 + 2 * 50
    assert client.post("/crates/open", headers=dan).status_code == 404


def test_bought_crate_gives_item_and_bonus_coins(client, make_user):
    dan = make_user("dan")
    walk(client, dan, 2500)
    r = client.post("/shop/lucky", headers=dan).json()
    assert r["rarity"] in RARITIES and ITEMS[r["item"]] == r["rarity"]
    assert r["coins"] == 20 + 100 - 50 + r["bonus"]


def test_equip_needs_an_owned_item_and_shows_on_leaderboard(client, make_user):
    dan = make_user("dan")
    walk(client, dan, 1000)
    item = client.post("/shop/lucky", headers=dan).json()["item"]
    other = next(i for i in ITEMS if i != item and i not in STARTERS)

    assert client.post("/avatar", json={"item": other}, headers=dan).status_code == 400
    assert client.post("/avatar", json={"item": item}, headers=dan).status_code == 200

    assert client.get("/me", headers=dan).json()["avatar"] == item
    assert client.get("/leaderboard", headers=dan).json()[0]["avatar"] == item
    owned = [i for i in client.get("/collection", headers=dan).json()["items"] if i["count"]]
    assert [i["item"] for i in owned] == [item]
