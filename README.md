# Step Quest

Walk, earn coins, beat your friends.

A game I built solo that turns daily steps into coins, characters, quests and friend leaderboards. An iPhone Shortcut sends steps from Apple Health to a Python server (FastAPI and SQLite), and a Flutter app shows the game. 70 server tests cover it.

Every 1000 steps = 60 coins. Open crates for collectible characters, finish daily quests, level up,
and compete with friends on a daily or weekly leaderboard.

Play it online: https://danthand005.github.io/step-quest/app/ with the demo account `demo` and password `stepquest-demo`. The server runs on Render's free plan, so the first request after a quiet spell takes about a minute, and new accounts are cleared when it restarts.

## Project links

| What | Where |
|---|---|
| Project website (GitHub Pages) | https://danthand005.github.io/step-quest/ |
| Repository | https://github.com/DANTHAND005/step-quest |
| Canvas Individual Project page | https://nku.instructure.com/courses/91834/pages/individual-project-page-of-daniel-than |
| Canvas Individual Project Progress page | https://nku.instructure.com/courses/91834/pages/individual-project-progress-page-of-daniel-than-in-ase420 |
| Server code | [`server/src/stepquest`](server/src/stepquest) |
| App code | [`app/lib`](app/lib) |
| Tests | [`server/tests`](server/tests) and [`app/test`](app/test) |
| User Manual | [`docs/user_manual.md`](docs/user_manual.md), [PDF](docs/user_manual.pdf) |
| Architecture and Design | [`docs/architecture.md`](docs/architecture.md), [PDF](docs/architecture.pdf) |
| Sprint 1 review and retrospective | [`docs/sprint1_review.md`](docs/sprint1_review.md), [`docs/sprint1_retrospective.md`](docs/sprint1_retrospective.md) |
| Final presentation | [`docs/Step Quest Final Presentation.pptx`](docs/Step%20Quest%20Final%20Presentation.pptx) |

```
iPhone Shortcut ──POST /steps──▶  Python server (FastAPI + SQLite)  ◀──── Flutter app
reads Apple Health                server/                                 app/
```

## Folders

| Folder | What's in it |
|---|---|
| `server/` | The Python API. All game logic and tests live here. |
| `app/` | The Flutter app: log in, today's steps, coins and crates, leaderboard, friends, collection, profile, stats, quests and shop. |
| `shortcut/` | How to build the iPhone Shortcut that sends your steps. |
| `docs/` | Marp slides with PDF exports: the user manual and the architecture doc. Also the walkthrough (`how_it_works.md`), the Sprint 1 review and retrospective, the final presentation (`Step Quest Final Presentation.pptx`), and the project website (`index.html`). |

## Run the server

Needs [uv](https://docs.astral.sh/uv/).

```bash
cd server
uv sync
uv run uvicorn stepquest.main:app --reload --host 0.0.0.0
```

Open http://localhost:8000/docs to try every route in the browser.

Run the tests:

```bash
cd server
uv run pytest
```

## Run the app

Start the server first (above). Then in a second terminal:

```bash
cd app
flutter create --project-name step_quest --platforms=web,windows,android .   # first time only
flutter pub get
flutter run -d chrome
```

`flutter create .` only adds the platform folders. It never overwrites the files already in `lib/`.

Other targets: `flutter run -d windows` (needs Visual Studio with "Desktop development with C++"),
or start an Android emulator and run `flutter run`. The app picks the right server address for each.

Run the app tests: `flutter test`

## How the app is organized

```
app/lib/
  main.dart                 starts the app, theme, picks login or home
  run_intro.dart            the login screen animation
  api.dart                  every server call + saved login (one method per route)
  widgets.dart              LoadView (loading/error/pull-to-refresh), Avatar, formatNumber
  screens/
    login_screen.dart       log in / create account
    home_screen.dart        bottom navigation bar, list of tabs
    today_tab.dart          steps today, goal, level, streak, coins, crates to open
    leaderboard_tab.dart    you + friends ranked, today or last 7 days, 3D podium
    friends_tab.dart        add by username, accept requests, friend list
    friend_stats_screen.dart  a friend's level, streak, badges and characters
    collection_tab.dart     all 31 characters, tap one to wear it
    profile_tab.dart        edit profile, badges, token for the iPhone Shortcut, log out
    stats_screen.dart       steps per day, personal bests, you vs friends
    quests_screen.dart      daily quests and the shop
    crate_dialog.dart       the crate opening animation
```

Adding a screen: add a method to `api.dart` for its route, make a `*_tab.dart` that wraps its content in
`LoadView`, and add one line to the `tabs` list in `home_screen.dart`.

## How the server is organized

```
server/src/stepquest/
  main.py      creates the app, turns ValueError into a 400 response
  schema.sql   every table
  db.py        opens the database
  auth.py      sign up, log in, tokens
  steps.py     saving steps, totals, coins
  social.py    friends, leaderboard, friend stats
  history.py   steps per day for the last 30 days
  progress.py  daily goal, streaks, levels, badges
  profile.py   display name, color, bio
  crates.py    rarity table, opening a crate, collection, avatar
  economy.py   daily quests, shop, coin ledger
  api.py       every route (thin: read request -> call a function -> return)
```

Rules that keep it simple:

1. **Logic files never touch HTTP.** Every file except `api.py` and `main.py` takes a database connection and plain values. That makes them easy to test.
2. **Routes never hold logic.** `api.py` only reads the request and calls a logic function.
3. **Bad input = `raise ValueError("message")`.** The user gets a 400 with that message. Nothing else to set up.
4. **All SQL uses `?` placeholders.** Never put values into SQL with f-strings.

## Adding a feature

Example: a daily streak.

1. **Data?** Add a table to `schema.sql` if needed (a streak can be computed from `step_days`, so none here).
2. **Logic.** Add `def streak(db, user_id)` to `steps.py`, or a new file like `streaks.py` if it's a big feature.
3. **Route.** Add `@router.get("/streak")` to `api.py` that calls it.
4. **Tests.** A unit test for the logic, an integration test for the route.
5. Run `uv run pytest`.

## API

All routes except signup and login need `Authorization: Bearer <token>`.

| Method | Route | Body / query | Returns |
|---|---|---|---|
| POST | `/auth/signup` | `{username, password}` | `{token}` |
| POST | `/auth/login` | `{username, password}` | `{token}` |
| GET | `/me` | | `{username, today, week, total, coins}` |
| POST | `/steps` | `{"days": [{"date": "2026-10-10", "steps": 8423}]}` | same as `/me` minus username |
| POST | `/steps/today` | `{"steps": 8423}` | `{today, coins}` |
| GET | `/friends` | | `{friends: [...], requests: [...]}` |
| POST | `/friends/request` | `{username}` | `{ok}` |
| POST | `/friends/{id}/accept` | | `{ok}` |
| GET | `/leaderboard` | `?range=today` or `?range=week` | `[{username, steps, avatar}]` |
| GET | `/friends/{username}/stats` | | a friend's profile, steps, progress and characters |
| GET | `/history` | | steps for each of the last 30 days |
| GET | `/profile` | | `{username, display_name, color, bio}` |
| POST | `/profile` | `{display_name, color, bio}` | the saved profile |
| GET | `/progress` | | goal, streaks, level, badges, stats |
| POST | `/goal` | `{goal}` (1,000 to 50,000) | the updated progress |
| GET | `/quests` | | today's three quests with steps, reward and claimed |
| POST | `/quests/{quest_id}/claim` | | `{today, week, total, coins}` |
| GET | `/shop` | | the crates for sale and their prices |
| POST | `/shop/{product_id}` | | the character found plus the new coin total |
| GET | `/collection` | | all 31 characters with owned flags, and the worn one |
| POST | `/avatar` | `{item}` | `{ok}` |

## Security

- Passwords hashed with scrypt. Login locks a username for 15 min after 5 wrong tries, and the error never says whether the username exists.
- Users are always found from their token, never from the request body.
- Steps must be 0-100,000 per day, not in the future, max 31 days per upload. A bad upload saves nothing.

**Known limit:** steps are sent by the user's phone, so someone could send fake numbers with their own token. The daily cap limits the damage. Fine for a game between friends.

## Tests

| Type | Folder | Covers |
|---|---|---|
| Unit | `tests/unit/` | coins math, date ranges, passwords, signup rules, login lockout, streaks, levels, history |
| Integration | `tests/integration/` | every route through the real API and a real (temporary) database |
| Regression | `tests/regression/` | one test per fixed bug |
| Acceptance | `tests/acceptance/` | user stories start to finish |

Every test gets its own empty database, so tests never touch real data. The server has 70 tests. The app has 5 widget tests (`flutter test`).
