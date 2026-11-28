# Campus Wars

Campus Wars combines campus competition with the Don't Laugh party game.

## Deployment overview

- Frontend: Vercel, project root `apps/web`.
- API and WebSockets: Render Docker web service, configured by the root `render.yaml`.
- Database: Render PostgreSQL.
- Realtime channel layer: Render Key Value (Redis-compatible).

### Deploy the API on Render

1. Push/merge the deployment configuration to the branch you intend to deploy.
2. In Render, choose **New → Blueprint**, connect this repository, and select the repository branch.
3. Render reads `render.yaml` and provisions the API, PostgreSQL database, and Redis-compatible Key Value service. Review the service plans and prices before confirming creation.
4. After the API service is created, copy its `onrender.com` URL.
5. In the API service environment, set:
   - `CORS_ALLOWED_ORIGINS` = the exact Vercel site origin, e.g. `https://your-project.vercel.app`
   - `CSRF_TRUSTED_ORIGINS` = the same full HTTPS origin.
6. Wait for the API health check at `/api/health/` to pass.

The API container applies migrations and seeds the challenge catalogue on startup. Do not set `DJANGO_DEBUG=true` in production. Render injects the database and Redis connection strings through the Blueprint.

### Deploy the web app on Vercel

1. Import this GitHub repository in Vercel.
2. Set **Root Directory** to `apps/web`.
3. Keep the build command as `npm run build` and output settings at their defaults.
4. Add environment variable `NEXT_PUBLIC_API_URL` with the Render API origin, e.g. `https://campuswars-api.onrender.com` (no trailing slash).
5. Deploy. Then add the resulting Vercel origin to the API's `CORS_ALLOWED_ORIGINS` and `CSRF_TRUSTED_ORIGINS` and redeploy the API if required.

### Production notes

- WebSocket clients derive `wss://` from the HTTPS API origin.
- Redis-backed Channels is required for multi-instance production.
- The current account client stores JWTs in browser localStorage; consider moving to secure HttpOnly cookies before a public production launch.
- Multiplayer round timeout progression and anti-cheat controls still need further hardening before treating competitive scores as authoritative.
- Review Render plan costs before provisioning; database and Redis services may incur charges.

## Local development

### API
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

### Web
```bash
cd apps/web
npm install
npm run dev
```

Set `NEXT_PUBLIC_API_URL=http://localhost:8000` in `apps/web/.env.local`.
