"""Shared status page for the HTTP server and static exporter."""

from importlib.resources import files

STATUS_PAGE = files(__package__).joinpath("status.html").read_text(encoding="utf-8")
