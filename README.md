# JCentic Hub

A personal, local, Windows-only app with many small tools.

## Everyday use

Set up once, from the project folder. The desktop app needs Rust and the
Microsoft C++ build tools.

```powershell
cd frontend; npm run build; cd ..
cd desktop; npm install; npm run build; cd ..
.\scripts\install-startup.ps1
```

It starts by itself each time you sign in, with only the water drop by the clock.
Click the drop to open it. http://localhost:8000 works in a browser too.

| To | Run |
|---|---|
| Update to the latest `main` | `.\scripts\update.ps1` |
| Reset a forgotten PIN | `uv run python -m app.reset_pin` in `backend` |
| Stop starting with Windows | `.\scripts\uninstall-startup.ps1` |

Your data and the log (`jhub.log`) are in `%LOCALAPPDATA%\JHub`. The database is
updated at start only while this folder is on `main`.

## Desktop window

A thin Tauri window over the running server, in `desktop/`. While working on it,
run `npm run dev` in `desktop`. Choose Quit on the everyday app's drop first, so
there is only one. Opening the everyday app a second time shows the one already
running.

Minimizing turns the window into black water that flows into a small pill at the
top of the screen. Click the pill to pour it back. With "Animation effects" off in
Windows, the window is simply swapped for the pill.

Closing the window leaves JCentic Hub in the tray, by the clock. Click the water
drop to open it again, or right-click it and choose Quit to end the desktop app.
The server keeps running.

## Development

Test data lives in `data/`. Run `uv run fastapi dev --port 8001` in `backend` and
`npm run dev` in `frontend`.
