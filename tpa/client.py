"""HTTP client for Thinepod Physical AI APIs."""

from __future__ import annotations

import json
import os
from typing import Any

import httpx


class ThinepodPaClient:
    def __init__(
        self,
        api_base: str | None = None,
        cookie: str | None = None,
        email: str | None = None,
    ) -> None:
        self.api_base = (api_base or os.environ.get("THINEPOD_API") or "http://127.0.0.1:3001").rstrip(
            "/"
        )
        self.cookie = cookie or os.environ.get("THINEPOD_SESSION_COOKIE") or ""
        self.email = email or os.environ.get("THINEPOD_MATRIX_EMAIL") or "jubayer.1228@gmail.com"
        self._client = httpx.Client(timeout=120.0)

    def _headers(self) -> dict[str, str]:
        h = {"Content-Type": "application/json"}
        if self.cookie:
            h["Cookie"] = self.cookie
        return h

    def ensure_session(self) -> None:
        if self.cookie:
            try:
                self.get("/api/auth/me")
                return
            except Exception:
                self.cookie = ""
        health = self.get("/api/health")
        if health.get("mode") == "production":
            raise RuntimeError(
                "Production API requires THINEPOD_SESSION_COOKIE from a signed-in browser."
            )
        r = self._client.post(
            f"{self.api_base}/api/auth/dev-login",
            json={"email": self.email},
            headers={"Content-Type": "application/json"},
        )
        if r.status_code >= 400:
            raise RuntimeError(f"dev-login failed: {r.status_code} {r.text}")
        raw = r.headers.get("set-cookie") or ""
        for part in raw.split(","):
            if "thinepod_session=" in part:
                self.cookie = part.split(";")[0].strip()
                break
        if not self.cookie:
            # httpx may expose get_set_cookie
            for c in getattr(r.headers, "get_list", lambda _k: [])("set-cookie") or []:
                if c.startswith("thinepod_session="):
                    self.cookie = c.split(";")[0]
                    break
        if not self.cookie:
            raise RuntimeError("dev-login returned no session cookie")

    def get(self, path: str) -> Any:
        r = self._client.get(f"{self.api_base}{path}", headers=self._headers())
        if r.status_code >= 400:
            raise RuntimeError(f"{r.status_code} {r.text[:400]}")
        return r.json()

    def post(self, path: str, body: dict | None = None) -> Any:
        r = self._client.post(
            f"{self.api_base}{path}",
            headers=self._headers(),
            content=json.dumps(body or {}),
        )
        if r.status_code >= 400:
            raise RuntimeError(f"{r.status_code} {r.text[:400]}")
        return r.json()

    def storage_info(self) -> Any:
        self.ensure_session()
        return self.get("/api/physical-ai/storage")

    def cookbook(self) -> Any:
        self.ensure_session()
        return self.get("/api/physical-ai/cookbook")

    def submit_workflow(self, cookbook_id: str, *, dry_run: bool = True) -> Any:
        self.ensure_session()
        return self.post(
            "/api/physical-ai/workflows",
            {"cookbookId": cookbook_id, "dryRun": dry_run},
        )

    def advance(self, run_id: str) -> Any:
        self.ensure_session()
        return self.post(f"/api/physical-ai/workflows/{run_id}/advance", {})

    def artifacts(self, run_id: str) -> Any:
        self.ensure_session()
        return self.get(f"/api/physical-ai/workflows/{run_id}/artifacts")
