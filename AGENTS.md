# Log Tracker — Agent Context

## Project Overview

A lightweight FastAPI web application for browsing and filtering log files on the local filesystem. Single-page dark-themed UI, no database, no auth.

## Stack

- **Backend:** Python 3, FastAPI, uvicorn
- **Frontend:** Vanilla JS, single HTML file (`static/index.html`)
- **Config:** `config.yaml` (log file definitions)
- **Containerization:** Docker / docker-compose

## Project Structure

```
log-tracker/
├── app/
│   ├── main.py          # FastAPI app — API routes and static file serving
│   ├── config.py        # Loads config.yaml
│   └── log_reader.py    # Log parsing and filtering logic
├── static/
│   └── index.html       # Single-page UI (all HTML/CSS/JS in one file)
├── config.yaml          # Log file path definitions
├── Dockerfile
├── docker-compose.yaml
└── requirements.txt
```

## Key Design Decisions

- **No persistence:** Logs are read fresh from disk on every request.
- **No authentication:** Intended for local or SSH-tunneled access only.
- **File IDs are positional:** Log files are identified by their index in `config.yaml`. IDs shift if entries are reordered.
- **Filtering is server-side:** All filtering (level, search, datetime, tail) happens in `log_reader.py`.
- **`tail` applies after filtering:** The last N matching entries are returned, not the last N lines of the file.

## Supported Log Formats

Two formats are parsed in `app/log_reader.py`:

**Format 1:**
```
2026-05-14T18:16:00Z INFO     src.scheduler: message here
```

**Format 2:**
```
[2026-05-25 15:16:08] [WARNING] [__main__] message here
```

Format 2 timestamps are treated as UTC. All timestamps are normalized to ISO 8601 UTC (`YYYY-MM-DDTHH:MM:SSZ`) in API responses.

Lines that match neither pattern are silently skipped.

## API

| Endpoint | Method | Description |
|----------|--------|-------------|
| `/api/files` | GET | List configured log files |
| `/api/logs/{file_id}` | GET | Fetch filtered log entries |

### `/api/logs/{file_id}` query parameters

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `tail` | int | 100 | Last N matching entries (0 = all) |
| `level` | string | — | Severity level; comma-separated for multiple (e.g. `ERROR,CRITICAL`) |
| `search` | string | — | Case-insensitive substring match across the full raw line |
| `from_dt` | ISO 8601 | — | Start of datetime range (UTC) |
| `to_dt` | ISO 8601 | — | End of datetime range (UTC) |

### Response shape for `/api/logs/{file_id}`

```json
{
  "file": "Scheduler",
  "count": 42,
  "entries": [
    {
      "timestamp": "2026-05-14T18:16:00Z",
      "level": "INFO",
      "source": "src.scheduler",
      "message": "message here"
    }
  ]
}
```

## Running Locally

```bash
pip install -r requirements.txt
uvicorn app.main:app --host 0.0.0.0 --port 8000
```

## Configuration

`config.yaml` format:

```yaml
log_files:
  - name: "Scheduler"
    path: "/var/log/myapp/scheduler.log"
  - name: "Publisher"
    path: "/var/log/myapp/publisher.log"
```

Paths must be accessible on the machine running the app. Missing files return an empty entries list (no error).
