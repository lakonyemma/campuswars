# Campus Wars API

Django REST Framework API with Django Channels ASGI support.

## Run locally

```bash
cd apps/api
python -m venv .venv
# Windows PowerShell: .venv\\Scripts\\Activate.ps1
# macOS/Linux: source .venv/bin/activate
pip install -r requirements.txt
python manage.py migrate
python manage.py seed_challenges
python manage.py runserver
```

Health check: http://127.0.0.1:8000/api/health/

WebSocket smoke-test endpoint: ws://127.0.0.1:8000/ws/lobby/

The WebSocket consumer is only a connectivity scaffold. Authoritative match state, authentication, Redis channel layers, room membership and anti-cheat validation are not implemented yet.

## Player account API

- `POST /api/games/register/` — create a player account. Send `username`, `email`, `password`, and optional `campus_name`.
- `POST /api/auth/token/` — exchange username and password for JWT access and refresh tokens.
- `POST /api/auth/token/refresh/` — refresh an expired access token.
- `GET /api/games/profile/` — retrieve the signed-in player's profile.
- `POST /api/games/results/` — save a completed Don't Laugh match. Send `rounds_played: 5` and `rounds_survived: 0..5`; the API calculates the score at 100 points per survived round.
- `GET /api/games/my-results/` — list the signed-in player's saved matches.
- `GET /api/games/leaderboard/` — public top-50 player leaderboard.
- `GET /api/games/campus-leaderboard/` — public campus totals ranked by accumulated player scores.

All endpoints except registration, token issuance, challenge listing, and the public leaderboard require a valid JWT. The current Don't Laugh game uses self-reported survival; server-side score calculation prevents clients from directly submitting an arbitrary points value, but does not independently detect laughter or verify round outcomes.


## Multiplayer room API

- `POST /api/games/rooms/` — create an authenticated party room; optional `max_players` from 2 to 8.
- `POST /api/games/rooms/join/` — join a waiting room using its six-character `code`.
- `GET /api/games/rooms/{code}/` — retrieve a room lobby; only members can view it.

Room creation and joining are implemented. The current lobby refreshes by polling every four seconds; synchronized live match state and WebSocket room events are still future work.


## Room WebSocket protocol

Connect to `ws://127.0.0.1:8000/ws/rooms/{CODE}/`. After connecting, send an `auth` message containing the JWT access token. Once authenticated as a room member, the server sends `room.state` snapshots.

Supported client events:
- `player.ready` with a boolean `ready` value.
- `game.start` from the room host after at least two players have joined and every member is ready.

Room state updates are broadcast to all connected members. Configure `REDIS_URL` to use Redis-backed Channels in a multi-process deployment; without it, the API uses an in-memory channel layer suitable only for local development and single-process testing.
