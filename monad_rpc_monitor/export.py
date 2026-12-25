"""Static export: write the status page + JSON feed to a directory (e.g. for GitHub Pages)."""

from __future__ import annotations

import json
from pathlib import Path

from . import metrics
from .config import Config
from .monitor import Monitor
from .page import STATUS_PAGE


def export(monitor: Monitor, out_dir: str | Path) -> Path:
    out = Path(out_dir)
    (out / "api" / "v1").mkdir(parents=True, exist_ok=True)
    snap = monitor.snapshot()
    snap["static_export"] = True
    # Pages publishes on a best-effort 15-minute schedule.
    snap["stale_after_s"] = 30 * 60
    # Browser checks are opt-in and limited to the public, keyless URLs we ship.
    public = Config.load(Path(__file__).with_name("endpoints.toml"))
    public_urls = {e.url for e in public.endpoints}
    for endpoint in snap["endpoints"]:
        endpoint["browser_probe"] = endpoint["url"] in public_urls
    (out / "index.html").write_text(STATUS_PAGE)
    (out / "api" / "v1" / "status.json").write_text(json.dumps(snap, indent=1))
    (out / "metrics").write_text(metrics.render(snap))
    (out / ".nojekyll").touch()
    return out
