# GhostGram 👻

A local-only Instagram-inspired learning project for Kali Linux. It includes:
- Tkinter GUI
- Terminal CLI chat
- User registration and login
- SQLite storage
- bcrypt password hashing
- Activity logging
- Local TCP API bound only to `127.0.0.1`

This is an independent demo app. It does not connect to Instagram or create Instagram accounts.

## Requirements
- Python 3.10+
- Tkinter (`python3-tk` on Kali/Debian)
- `bcrypt`

## Install on Kali Linux

```bash
sudo apt update
sudo apt install -y python3 python3-venv python3-tk
cd GhostGram
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

## Run the GUI

```bash
python3 app.py
```

The GUI starts the local backend automatically. Register two local users (for example `whiteghost` and `hacker01`) to test messaging.

## Run the CLI

Keep the GUI/backend running, open another terminal in the project directory, activate the same venv, then:

```bash
python3 cli.py
```

Register/login in the CLI. GUI and CLI share the same local database and can message each other.

## Data locations
- Database: `data/ghostgram.db`
- Activity log: `logs/activity.log`

## Important
- The API listens only on localhost (`127.0.0.1:8765`).
- This is a learning prototype, not production-ready software.
- Use a unique demo password; do not reuse a real account password.
- To reset the demo data, stop GhostGram and delete `data/ghostgram.db` and `logs/activity.log`.
