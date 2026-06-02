import re
from datetime import datetime, timezone
from pathlib import Path
from typing import List, Optional, Dict

# Format 1: 2026-05-14T18:16:00Z INFO     src.scheduler: message
LOG_PATTERN_1 = re.compile(
    r"^(\d{4}-\d{2}-\d{2}T[\d:]+Z)\s+"
    r"(DEBUG|INFO|WARNING|ERROR|CRITICAL)\s+"
    r"(\S+?):\s+"
    r"(.*)$"
)

# Format 2: [2026-05-25 15:16:08] [WARNING] [__main__] message
LOG_PATTERN_2 = re.compile(
    r"^\[(\d{4}-\d{2}-\d{2} [\d:]+)\]\s+"
    r"\[(DEBUG|INFO|WARNING|ERROR|CRITICAL)\]\s+"
    r"\[(\S+?)\]\s+"
    r"(.*)$"
)


def parse_line(line: str) -> Optional[Dict[str, str]]:
    """Parse a single log line into structured fields, supporting two formats."""
    s = line.strip()

    m = LOG_PATTERN_1.match(s)
    if m:
        return {
            "timestamp": m.group(1),
            "level": m.group(2),
            "source": m.group(3),
            "message": m.group(4),
        }

    m = LOG_PATTERN_2.match(s)
    if m:
        # Normalize timestamp to ISO 8601 UTC format
        ts = datetime.strptime(m.group(1), "%Y-%m-%d %H:%M:%S").replace(tzinfo=timezone.utc)
        return {
            "timestamp": ts.strftime("%Y-%m-%dT%H:%M:%SZ"),
            "level": m.group(2),
            "source": m.group(3),
            "message": m.group(4),
        }

    return None


def read_logs(
    file_path: str,
    tail: int = 100,
    level: Optional[str] = None,
    search: Optional[str] = None,
    from_dt: Optional[str] = None,
    to_dt: Optional[str] = None,
) -> List[Dict[str, str]]:
    """Read and filter log entries from a file.

    Args:
        file_path: Path to the log file.
        tail: Number of last lines to read (0 = all).
        level: Filter by severity level (comma-separated for multiple).
        search: Text substring filter.
        from_dt: Start datetime (ISO 8601).
        to_dt: End datetime (ISO 8601).
    """
    path = Path(file_path)
    if not path.exists():
        return []

    with open(path, "r", encoding="utf-8", errors="replace") as f:
        lines = f.readlines()

    # Parse levels filter
    levels = None
    if level:
        levels = {l.strip().upper() for l in level.split(",")}

    # Parse datetime bounds
    dt_from = None
    dt_to = None
    if from_dt:
        dt_from = datetime.fromisoformat(from_dt.replace("Z", "+00:00"))
    if to_dt:
        dt_to = datetime.fromisoformat(to_dt.replace("Z", "+00:00"))

    results = []
    for line in lines:
        entry = parse_line(line)
        if not entry:
            continue

        # Level filter
        if levels and entry["level"] not in levels:
            continue

        # Text search
        if search and search.lower() not in line.lower():
            continue

        # Datetime filter
        if dt_from or dt_to:
            entry_dt = datetime.fromisoformat(
                entry["timestamp"].replace("Z", "+00:00")
            )
            if dt_from and entry_dt < dt_from:
                continue
            if dt_to and entry_dt > dt_to:
                continue

        results.append(entry)

    # Apply tail as a limit on filtered results
    if tail and tail > 0:
        results = results[-tail:]

    return results
