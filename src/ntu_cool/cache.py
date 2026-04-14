from __future__ import annotations

import json
import os
import time
from pathlib import Path
from typing import Any


class JsonCache:
    def __init__(self, root: Path | None = None) -> None:
        self._root = root or Path.home() / ".ntu-cool" / "cache"
        self._root.mkdir(parents=True, exist_ok=True)

    def get(self, key: str, ttl_s: float) -> Any | None:
        path = self._path(key)
        if not path.exists():
            return None
        age = time.time() - path.stat().st_mtime
        if age > ttl_s:
            return None
        with path.open("r", encoding="utf-8") as fp:
            return json.load(fp)

    def set(self, key: str, value: Any) -> None:
        path = self._path(key)
        tmp = path.with_suffix(".tmp")
        with tmp.open("w", encoding="utf-8") as fp:
            json.dump(value, fp, ensure_ascii=False)
        os.replace(tmp, path)

    def clear(self) -> None:
        if not self._root.exists():
            return
        for path in self._root.iterdir():
            path.unlink()

    def _path(self, key: str) -> Path:
        return self._root / f"{key}.json"
