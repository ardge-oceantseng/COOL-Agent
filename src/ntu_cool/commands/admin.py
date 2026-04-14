from __future__ import annotations

import shutil
from pathlib import Path

import click

from ntu_cool.client import CanvasClient
from ntu_cool.session import SessionStore


def reset() -> None:
    SessionStore().clear()
    cache_dir = Path.home() / ".ntu-cool"
    if cache_dir.exists():
        shutil.rmtree(cache_dir)
    click.echo("Cleared session and cache.")


def whoami() -> None:
    client = CanvasClient(SessionStore().load())
    user = client.get("/users/self")
    click.echo(f"{user.get('name', '')} <{user.get('primary_email', '')}>")
