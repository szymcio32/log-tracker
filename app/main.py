from fastapi import FastAPI, Query, HTTPException
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse
from typing import Optional

from app.config import load_config
from app.log_reader import read_logs

app = FastAPI(title="Log Tracker")

# Serve static files
app.mount("/static", StaticFiles(directory="static"), name="static")


@app.get("/")
async def index():
    return FileResponse("static/index.html")


@app.get("/api/files")
async def list_files():
    """Return configured log files."""
    files = load_config()
    return [{"id": i, "name": f["name"], "path": f["path"]} for i, f in enumerate(files)]


@app.get("/api/logs/{file_id}")
async def get_logs(
    file_id: int,
    tail: int = Query(100, ge=0, description="Last N lines (0=all)"),
    level: Optional[str] = Query(None, description="Comma-separated levels"),
    search: Optional[str] = Query(None, description="Text search"),
    from_dt: Optional[str] = Query(None, description="Start datetime ISO"),
    to_dt: Optional[str] = Query(None, description="End datetime ISO"),
):
    """Read and filter logs from a specific file."""
    files = load_config()
    if file_id < 0 or file_id >= len(files):
        raise HTTPException(status_code=404, detail="File not found")

    file_path = files[file_id]["path"]
    entries = read_logs(
        file_path=file_path,
        tail=tail,
        level=level,
        search=search,
        from_dt=from_dt,
        to_dt=to_dt,
    )
    return {"file": files[file_id]["name"], "count": len(entries), "entries": entries}
