from stepquest import crates


def test_migrate_items_maps_old_finds_within_rarity_and_drops_stale_avatar(conn):
    conn.execute("INSERT INTO users (username, pw_hash, api_token) VALUES ('a', 'x', 't')")
    conn.execute("INSERT INTO finds (user_id, item, rarity) VALUES (1, 'old', 'epic'), (1, 'dragon', 'mythic')")
    conn.execute("INSERT INTO avatars VALUES (1, 'old')")
    crates.migrate_items(conn)
    items = [r["item"] for r in conn.execute("SELECT item FROM finds ORDER BY id")]
    assert items[0] in crates.RARITIES["epic"][2] and items[1] == "dragon"
    assert conn.execute("SELECT COUNT(*) FROM avatars").fetchone()[0] == 0