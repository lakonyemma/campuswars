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
