# Log Tracker

A lightweight web application for browsing and filtering log files on the same system as the app.

## Features

- Select log files from a configurable list
- Filter logs by:
  - **Severity level** (DEBUG, INFO, WARNING, ERROR, CRITICAL)
  - **Text search** (case-insensitive substring match)
  - **Datetime range** (UTC, matches log timestamps directly)
  - **Last N lines** (applied to filtered results, default 100; set to 0 for all)
- Quick **"Placing Bet"** filter button for fast access to bet-related entries
- Dark-themed UI, color-coded by severity level
- Always reads fresh from disk — latest log entries always included

## Log Format

Two log formats are supported:

**Format 1:**
```
2026-05-14T18:16:00Z INFO     src.scheduler: message here
```

**Format 2:**
```
[2026-05-25 15:16:08] [WARNING] [__main__] message here
```

Fields: `TIMESTAMP LEVEL SOURCE MESSAGE`

Timestamps in Format 2 are treated as UTC.

## Configuration

Edit `config.yaml` to define log files:

```yaml
log_files:
  - name: "Scheduler"
    path: "/var/log/myapp/scheduler.log"
  - name: "Publisher"
    path: "/var/log/myapp/publisher.log"
```

Paths must be accessible on the same system the app runs on.

## Running

### With Docker (recommended)

1. Edit `config.yaml` with your log file paths.
2. In `docker-compose.yaml`, uncomment and update the volume mount to expose your log directories to the container:
   ```yaml
   volumes:
     - ./config.yaml:/app/config.yaml:ro
     - /var/log/myapp:/var/log/myapp:ro
   ```
3. Build and start:
   ```bash
   docker compose up --build
   ```
4. Open `http://localhost:8000`

### Without Docker

```bash
pip install -r requirements.txt
uvicorn app.main:app --host 0.0.0.0 --port 8000
```

## Remote Access via SSH Tunnel

If the app is running on a remote Linux machine (e.g. `141.227.139.43`), you can access it securely without opening any ports using an SSH tunnel.

The app listens on port 8000 on the remote machine. Forward it to a local port:

```bash
# Access via http://localhost:8000
ssh -L 8000:localhost:8000 user@141.227.139.43

# Or use a different local port, e.g. 9000:
ssh -L 9000:localhost:8000 user@141.227.139.43
```

Then open your browser at `http://localhost:8000` (or `http://localhost:9000`).

The tunnel stays active as long as the SSH session is open.

## Project Structure

```
log-tracker/
├── app/
│   ├── main.py          # FastAPI app — serves API and frontend
│   ├── config.py        # Loads config.yaml
│   └── log_reader.py    # Log parsing and filtering logic
├── static/
│   └── index.html       # Single-page dark-themed UI
├── config.yaml          # Log file definitions
├── Dockerfile
├── docker-compose.yaml
└── requirements.txt
```

## API

| Endpoint | Description |
|----------|-------------|
| `GET /api/files` | List configured log files |
| `GET /api/logs/{file_id}` | Fetch filtered log entries |

### Query parameters for `/api/logs/{file_id}`

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `tail` | int | 100 | Last N matching entries (0 = all) |
| `level` | string | — | Severity level (e.g. `WARNING`, comma-separated for multiple) |
| `search` | string | — | Case-insensitive text filter |
| `from_dt` | ISO 8601 | — | Start of datetime range (UTC) |
| `to_dt` | ISO 8601 | — | End of datetime range (UTC) |
