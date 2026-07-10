# Fridge — Fridge Inventory App

A local web app for seeing at a glance what's in your fridge, what's about to go bad,
and what you need to buy.

## Features

- **Inventory:** name / quantity / storage type (fridge · freezer · pantry) / date added / expiry date / memo
- **D-day warnings:** days until expiry are computed automatically and color-coded (fresh · soon · expired)
- **Shopping checklist:** a shopping list kept separate from inventory, with checkbox toggles
- **"What's in?" summary:** a plain-text summary of the current inventory (easy to copy and paste anywhere)

## Requirements

- Python 3.7+ (standard library only — no external packages, no database)

## Running

```bash
python3 server.py        # default port 8420
python3 server.py 9000   # custom port
```

Then open it in a browser:

- Same machine: `http://localhost:8420`
- Another device on the same network (phone, etc.): `http://<server-ip>:8420`

On mobile Safari/Chrome, "Add to Home Screen" makes it feel like a native app.

## API

Data is stored in `data.json`.

| Method | Path | Description |
|--------|------|-------------|
| GET | `/api/items` | List inventory |
| POST | `/api/items` | Add an item |
| PUT | `/api/items/<id>` | Update an item |
| DELETE | `/api/items/<id>` | Delete an item |
| GET | `/api/shopping` | List shopping items |
| POST | `/api/shopping` | Add a shopping item |
| PUT | `/api/shopping/<id>` | Update (`{"done":true}` toggles the checkbox) |
| DELETE | `/api/shopping/<id>` | Delete |

## Always-on (optional)

To keep the server running in the background:

- **macOS:** launchd (`~/Library/LaunchAgents/*.plist`)
- **Linux:** a systemd user service, or `nohup python3 server.py &`
- **Anywhere:** run inside a `tmux` / `screen` session

Depending on your firewall, using the system Python (`/usr/bin/python3`)
tends to avoid permission prompts.

## Data & privacy

- The `data.json` in this repo is an **empty sample**. Real data only accumulates locally as you use the app.
- Check `.gitignore` so personal data isn't committed by accident.
- There is **no authentication** — use it only on a trusted private network.
  If you need to expose it externally, put a reverse proxy with auth
  (or something like Cloudflare Tunnel) in front of it.

## License

MIT — use it, modify it, redistribute it freely. See `LICENSE`.
