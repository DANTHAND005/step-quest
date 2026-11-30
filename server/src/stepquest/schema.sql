CREATE TABLE IF NOT EXISTS users (
    id        INTEGER PRIMARY KEY,
    username  TEXT UNIQUE NOT NULL,
    pw_hash   TEXT NOT NULL,
    api_token TEXT UNIQUE NOT NULL
);

CREATE TABLE IF NOT EXISTS step_days (
    user_id INTEGER NOT NULL REFERENCES users(id),
    date    TEXT NOT NULL,
    steps   INTEGER NOT NULL CHECK (steps BETWEEN 0 AND 100000),
    PRIMARY KEY (user_id, date)
);

CREATE TABLE IF NOT EXISTS friends (
    user_id   INTEGER NOT NULL REFERENCES users(id),
    friend_id INTEGER NOT NULL REFERENCES users(id),
    status    TEXT NOT NULL CHECK (status IN ('pending', 'accepted')),
    PRIMARY KEY (user_id, friend_id)
);

CREATE TABLE IF NOT EXISTS finds (
    id      INTEGER PRIMARY KEY,
    user_id INTEGER NOT NULL REFERENCES users(id),
    item    TEXT NOT NULL,
    rarity  TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS profiles (
    user_id      INTEGER PRIMARY KEY REFERENCES users(id),
    goal         INTEGER NOT NULL DEFAULT 8000,
    display_name TEXT,
    color        TEXT,
    bio          TEXT
);

CREATE TABLE IF NOT EXISTS ledger (
    id      INTEGER PRIMARY KEY,
    user_id INTEGER NOT NULL REFERENCES users(id),
    date    TEXT NOT NULL,
    reason  TEXT NOT NULL,
    coins   INTEGER NOT NULL
);

CREATE TABLE IF NOT EXISTS avatars (
    user_id INTEGER PRIMARY KEY REFERENCES users(id),
    item    TEXT NOT NULL
);
