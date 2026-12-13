# JCentic Hub

A personal, local, Windows-only app with many small tools.

## Everyday use

Set up once, from the project folder:

```powershell
cd frontend; npm run build; cd ..
.\scripts\install-startup.ps1
```

Then open http://localhost:8000. It starts by itself each time you sign in.

| To | Run |
|---|---|
| Use a new version | `npm run build` in `frontend`, then `Stop-ScheduledTask 'JCentic Hub'` and `Start-ScheduledTask 'JCentic Hub'` |
| Reset a forgotten PIN | `uv run python -m app.reset_pin` in `backend` |
| Stop starting with Windows | `.\scripts\uninstall-startup.ps1` |

Your data and the log (`jhub.log`) are in `%LOCALAPPDATA%\JHub`. The database is
updated at start only while this folder is on `main`.

## Development

Test data lives in `data/`. Run `uv run fastapi dev --port 8001` in `backend` and
`npm run dev` in `frontend`.
