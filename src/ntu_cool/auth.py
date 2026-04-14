from __future__ import annotations

import asyncio
import re
from typing import Any

import click
from playwright.async_api import async_playwright

from ntu_cool.session import SessionStore

LOGGED_IN_URL_RE = re.compile(r"^https://cool\.ntu\.edu\.tw/(\?.*)?$")
RELEVANT_COOKIES = {"canvas_session", "_csrf_token", "log_session_id", "_normandy_session"}
USER_DATA_DIR = "~/.ntu-cool/chromium"


def extract_relevant_cookies(raw: list[dict[str, Any]]) -> dict[str, str]:
    out: dict[str, str] = {}
    for c in raw:
        if c.get("domain", "").endswith("cool.ntu.edu.tw") and c["name"] in RELEVANT_COOKIES:
            out[c["name"]] = c["value"]
    return out


async def _run_login() -> tuple[str, dict[str, str]]:
    from pathlib import Path

    user_data_dir = Path(USER_DATA_DIR).expanduser()
    user_data_dir.mkdir(parents=True, exist_ok=True)

    async with async_playwright() as p:
        context = await p.chromium.launch_persistent_context(
            str(user_data_dir),
            headless=False,
            viewport={"width": 1200, "height": 900},
        )
        page = await context.new_page()
        await page.goto("https://cool.ntu.edu.tw")

        click.echo("請在剛開啟的視窗中以 NTU 帳號登入，登入完成後本程式會自動偵測。")

        try:
            await page.wait_for_url(LOGGED_IN_URL_RE, timeout=180_000)
        except Exception:
            await context.close()
            raise SystemExit(3)

        raw_cookies = await context.cookies("https://cool.ntu.edu.tw")
        cookies = extract_relevant_cookies(raw_cookies)

        profile = await page.evaluate(
            "fetch('/api/v1/users/self', {headers:{Accept:'application/json'}})"
            ".then(r=>r.json())"
        )
        user_id = str(profile.get("login_id") or profile.get("id") or "")

        await context.close()
        return user_id, cookies


def setup() -> None:
    user_id, cookies = asyncio.run(_run_login())
    if not cookies or not user_id:
        raise click.ClickException("failed to capture session")
    SessionStore().save(user_id=user_id, cookies=cookies)
    click.echo(f"已儲存 {user_id} 的登入狀態。")
