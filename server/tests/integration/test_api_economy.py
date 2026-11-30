def walk(client, headers, steps):
    client.post("/steps/today", json={"steps": steps}, headers=headers)


def coins(client, headers):
    return client.get("/me", headers=headers).json()["coins"]


def test_quests_unlock_with_steps_and_pay_once(client, make_user):
    dan = make_user("dan")
    walk(client, dan, 3500)

    quests = {q["id"]: q for q in client.get("/quests", headers=dan).json()}
    assert quests["warmup"]["done"] and not quests["stride"]["done"]
    assert quests["goal"]["target"] == 8000

    before = coins(client, dan)
    assert client.post("/quests/stride/claim", headers=dan).status_code == 400
    assert client.post("/quests/warmup/claim", headers=dan).json()["coins"] == before + 10
    assert client.post("/quests/warmup/claim", headers=dan).status_code == 400
    assert client.post("/quests/nope/claim", headers=dan).status_code == 400
    assert client.get("/quests", headers=dan).json()[0]["claimed"]


def test_shop_sells_crates_for_coins(client, make_user):
    dan = make_user("dan")
    assert client.get("/shop", headers=dan).json()[0]["price"] == 50
    assert client.post("/shop/lucky", headers=dan).status_code == 400

    walk(client, dan, 10_000)
    before = coins(client, dan)
    prize = client.post("/shop/lucky", headers=dan).json()
    assert prize["coins"] == before - 50 + prize["bonus"]

    owned = [i for i in client.get("/collection", headers=dan).json()["items"] if i["count"]]
    assert [i["item"] for i in owned] == [prize["item"]]
    assert client.post("/shop/nope", headers=dan).status_code == 400


def test_gold_crate_is_at_least_rare(client, make_user):
    dan = make_user("dan")
    walk(client, dan, 100_000)
    for _ in range(5):
        assert client.post("/shop/gold", headers=dan).json()["rarity"] not in ("common", "uncommon")
