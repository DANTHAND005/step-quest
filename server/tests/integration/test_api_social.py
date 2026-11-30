from datetime import date

from conftest import befriend

TODAY = date.today().isoformat()


def names(rows):
    return [r["username"] for r in rows]


def test_request_then_accept(client, make_user):
    dan, sam = make_user("dan"), make_user("sam")
    client.post("/friends/request", json={"username": "sam"}, headers=dan)

    sam_view = client.get("/friends", headers=sam).json()
    assert names(sam_view["requests"]) == ["dan"]
    assert sam_view["friends"] == []

    client.post(f"/friends/{sam_view['requests'][0]['id']}/accept", headers=sam)
    assert names(client.get("/friends", headers=dan).json()["friends"]) == ["sam"]
    assert names(client.get("/friends", headers=sam).json()["friends"]) == ["dan"]
    assert client.get("/friends", headers=sam).json()["requests"] == []


def test_both_sending_requests_makes_friends(client, make_user):
    dan, sam = make_user("dan"), make_user("sam")
    client.post("/friends/request", json={"username": "sam"}, headers=dan)
    client.post("/friends/request", json={"username": "dan"}, headers=sam)
    assert names(client.get("/friends", headers=dan).json()["friends"]) == ["sam"]


def test_request_errors(client, make_user):
    dan = make_user("dan")
    make_user("sam")
    assert client.post("/friends/request", json={"username": "ghost"}, headers=dan).status_code == 400
    assert client.post("/friends/request", json={"username": "dan"}, headers=dan).status_code == 400
    client.post("/friends/request", json={"username": "sam"}, headers=dan)
    assert client.post("/friends/request", json={"username": "sam"}, headers=dan).status_code == 400


def test_cannot_accept_without_request(client, make_user):
    dan = make_user("dan")
    make_user("sam")
    assert client.post("/friends/2/accept", headers=dan).status_code == 400


def test_leaderboard_has_me_and_friends_only(client, make_user):
    dan, sam, amy = make_user("dan"), make_user("sam"), make_user("amy")
    befriend(client, dan, sam, "sam")
    client.post("/steps", json={"days": [{"date": TODAY, "steps": 2000}]}, headers=dan)
    client.post("/steps", json={"days": [{"date": TODAY, "steps": 9000}]}, headers=sam)
    client.post("/steps", json={"days": [{"date": TODAY, "steps": 50000}]}, headers=amy)

    board = client.get("/leaderboard?range=today", headers=dan).json()
    assert [(r["username"], r["steps"]) for r in board] == [("sam", 9000), ("dan", 2000)]


def test_pending_friend_not_on_leaderboard(client, make_user):
    dan = make_user("dan")
    make_user("sam")
    client.post("/friends/request", json={"username": "sam"}, headers=dan)
    assert names(client.get("/leaderboard", headers=dan).json()) == ["dan"]


def test_profile_name_and_bio_show_to_friends(client, make_user):
    dan, sam = make_user("dan"), make_user("sam")
    befriend(client, dan, sam, "sam")
    saved = client.post(
        "/profile", json={"display_name": " Danny ", "color": "#2F80ED", "bio": "Walks a lot"}, headers=dan
    ).json()
    assert (saved["name"], saved["color"], saved["username"]) == ("Danny", "#2F80ED", "dan")
    row = next(r for r in client.get("/leaderboard", headers=sam).json() if r["username"] == "dan")
    assert (row["username"], row["name"], row["bio"]) == ("dan", "Danny", "Walks a lot")
    assert client.get("/friends", headers=sam).json()["friends"][0]["name"] == "Danny"


def test_profile_defaults_and_validation(client, make_user):
    dan = make_user("dan")
    assert client.get("/profile", headers=dan).json()["name"] == "dan"
    bad_color = {"display_name": "", "color": "#000000", "bio": ""}
    assert client.post("/profile", json=bad_color, headers=dan).status_code == 400
    long_bio = {"display_name": "", "color": "#2DB55D", "bio": "x" * 61}
    assert client.post("/profile", json=long_bio, headers=dan).status_code == 400


def test_saving_profile_keeps_the_goal(client, make_user):
    dan = make_user("dan")
    client.post("/goal", json={"goal": 12_000}, headers=dan)
    client.post("/profile", json={"display_name": "D", "color": "#2DB55D", "bio": ""}, headers=dan)
    assert client.get("/progress", headers=dan).json()["goal"] == 12_000


def test_leaderboard_bad_range(client, make_user):
    assert client.get("/leaderboard?range=year", headers=make_user("dan")).status_code == 400


def test_equipped_character_shows_on_leaderboard(client, make_user):
    dan = make_user("dan")
    assert client.post("/avatar", json={"item": "blob"}, headers=dan).status_code == 200
    assert client.get("/leaderboard", headers=dan).json()[0]["avatar"] == "blob"
    assert client.post("/avatar", json={"item": "cosmic"}, headers=dan).status_code == 400


def test_friend_stats_only_for_friends(client, make_user):
    dan, sam, eve = make_user("dan"), make_user("sam"), make_user("eve")
    client.post("/steps", json={"days": [{"date": TODAY, "steps": 12000}]}, headers=sam)
    assert client.get("/friends/sam/stats", headers=dan).status_code == 400

    befriend(client, dan, sam, "sam")
    stats = client.get("/friends/sam/stats", headers=dan).json()
    assert stats["username"] == "sam"
    assert stats["today"] == 12000
    assert stats["progress"]["level"] >= 1
    assert any(c["owned"] for c in stats["characters"])
    assert client.get("/friends/sam/stats", headers=eve).status_code == 400
    assert client.get("/friends/dan/stats", headers=dan).status_code == 200
