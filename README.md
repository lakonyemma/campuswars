# Campus Wars

Campus Wars is a social competitive gaming platform combining campus-versus-campus competition with party mini-games.

## Product direction

- **Solo Arena:** single-player challenges and progression.
- **Party Arena:** private rooms and public matchmaking.
- **Campus League:** universities compete through the results of their students.
- **First game mode:** Don't Laugh.

## Repository structure

```
apps/
  web/       Next.js web client
  api/       Django REST API and Channels
  mobile/    Future Expo application
docs/        Product and engineering documentation
```

## Development status

The repository is being initialized. The first milestone is a responsive web lobby and a minimal Django API foundation. Multiplayer synchronization, persistence, authentication and campus verification will be added in subsequent milestones.

## Local development

See [apps/web/README.md](apps/web/README.md) and [apps/api/README.md](apps/api/README.md) for setup instructions.
