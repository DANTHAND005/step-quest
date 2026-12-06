---
marp: true
paginate: true
title: Step Quest User Manual
---

# Step Quest: User Manual

ASE420 Individual Project · Daniel Than

Walk, earn coins, compete with friends. Every 1,000 steps = 60 coins.

---

# What Step Quest does

- Counts your steps automatically from Apple Health. No manual entry.
- Turns steps into coins: every 1,000 steps earns 10 coins and one free crate. An unopened crate counts as 50 coins, so each 1,000 steps adds 60.
- Opens crates for 31 collectible characters in six rarities, from common to mythic.
- Gives you daily quests, levels, streaks, and badges.
- Lets you add friends and compete on a daily or weekly leaderboard.

Three parts work together:

iPhone Shortcut → Python server → Flutter app

---

# What you need

- A PC that runs the server and stays on
- uv, to run the Python server
- Flutter, to run the app
- An iPhone with the Health app and the Shortcuts app
- Tailscale on the PC and the iPhone, with the same account, so the phone can reach the server

---

# Start the server

In a terminal:

```
cd server
uv sync
uv run uvicorn stepquest.main:app --reload --host 0.0.0.0
```

Open http://localhost:8000/docs to try every route in the browser.

---

# Start the app

Keep the server running. In a second terminal:

```
cd app
flutter create --project-name step_quest --platforms=web,windows,android .
flutter pub get
flutter run -d chrome
```

The `flutter create` line is only needed the first time.

---

# Create an account and log in

1. Open the app.
2. Choose the option to create an account.
3. Enter a username and a password.
4. Next time, log in with the same username and password.

After 5 wrong passwords, the username is locked for 15 minutes.

---

# Today tab

Shows:

- Your steps today in a ring, with your daily goal
- Your level, your streak, and your coins
- Your last 7 days
- Crates ready to open, one for every 1,000 steps
- Links to Your stats and to Quests and shop

Move the slider and tap Save goal to change your daily step goal.
The tab refreshes by itself every 5 seconds. Pull down to refresh it right away.

---

# Leaderboard tab

- Ranks you and your friends by steps.
- Switch between today and the last 7 days.
- Refreshes by itself every 5 seconds.

---

# Friends tab

- Add a friend by their username.
- Accept a friend request that someone sent you.
- See your friend list.

Once a request is accepted, you appear on each other's leaderboard.

Tap a friend to see their level, streak, badges, and characters.

---

# Crates and characters

- Every 1,000 steps gives you one crate. Open it from the Today tab.
- You can also buy crates in the shop: a Crate for 50 coins, or a Gold crate for 200 coins that is always rare or better.
- Each crate holds one character. Opening it also pays bonus coins, from 5 for common up to 400 for mythic.

---

# Rarities

| Rarity | Chance | Bonus coins |
|---|---:|---:|
| Common | 60% | 5 |
| Uncommon | 25% | 10 |
| Rare | 10% | 25 |
| Epic | 4% | 60 |
| Legendary | 1.2% | 150 |
| Mythic | 0.3% | 400 |

A Gold crate skips common and uncommon.

---

# Quests and shop

Open Quests and shop from the Today tab. Quests start fresh every morning.

| Daily quest | Reward |
|---|---:|
| Walk 3,000 steps | 10 coins |
| Walk 6,000 steps | 25 coins |
| Hit your daily goal | 50 coins |

Claim the reward once you finish a quest. The shop sells the two crates above.

---

# Your stats

Open Your stats from the Today tab.

- Steps per day for the last 7 or 30 days
- Your best day, best week, longest streak, and daily average
- You against your friends over the last 7 days

---

# Collection tab

- Shows all 31 characters. The ones you have not found yet are faded.
- Tap a character you own to wear it as your avatar.
- Your avatar shows on the leaderboard and in your friends' lists.

---

# Profile tab

- Edit your display name, bio, and theme color.
- Shows your badges, 10 in total, such as First steps, On fire, and Collector.
- Shows your token, which the iPhone Shortcut needs.
- Log out.

Keep your token private. Anyone who has it can send steps as you.

---

# Set up the iPhone Shortcut

In the Shortcuts app, make a new shortcut named Sync Step Quest with these actions:

1. Find Health Samples: type Steps, start date is today, group by Day
2. Calculate Statistics: Sum of the Health Samples
3. Get Contents of URL: http://PC-IP:8000/steps/today, method POST
   - Header: Authorization = Bearer YOUR-TOKEN
   - Body: JSON with one number field, steps, set to the Sum
4. Show Result (optional)

---

# Make the Shortcut automatic

In the Automation tab:

1. Tap + and choose Time of Day.
2. Pick a time and choose Run Immediately.
3. Add the action Run Shortcut and pick Sync Step Quest.

Make three: around noon, 6 PM, and 11:55 PM. Each sync replaces today's number, so extra syncs do no harm.

---

# Troubleshooting

| Reply | Meaning |
|---|---|
| Today and coins numbers | It worked |
| Log in first | The token is wrong. Copy only the token. |
| Not Found | The URL is wrong, or the server is an older version. Restart it. |
| Invalid HTTP request | A hidden character in the header. Delete it and type it again. |

---

# Known limits

- The server runs on one PC, so the PC has to be on.
- The app runs in Chrome or Windows. Friends can't install it on an iPhone yet.
- Reading Apple Health directly needs the paid Apple Developer Program, $99 per year. Step Quest uses an iPhone Shortcut to send the steps instead.
- Steps come from the user's phone, so someone could send fake numbers. A daily limit of 100,000 steps reduces the damage. It's fine for a game between friends.
