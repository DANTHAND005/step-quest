from datetime import date, timedelta


def test_steps_outside_week_not_counted_in_week(client, make_user):
    h = make_user("dan")
    today = date.today()
    client.post("/steps", json={"days": [
        {"date": (today - timedelta(days=7)).isoformat(), "steps": 5000},
        {"date": (today - timedelta(days=6)).isoformat(), "steps": 1000},
    ]}, headers=h)
    me = client.get("/me", headers=h).json()
    assert me["week"] == 1000
    assert me["total"] == 6000


def test_simultaneous_shop_buys_cannot_overspend(client, make_user):
    from concurrent.futures import ThreadPoolExecutor
    h = make_user("dan")
    client.post("/steps/today", json={"steps": 1000}, headers=h)
    with ThreadPoolExecutor(6) as pool:
        codes = list(pool.map(lambda _: client.post("/shop/lucky", headers=h).status_code, range(6)))
    assert sorted(codes) == [200, 400, 400, 400, 400, 400]
    assert client.get("/me", headers=h).json()["coins"] >= 0
