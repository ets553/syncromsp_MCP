"""Thin async HTTP client around the SyncroMSP REST API."""

from __future__ import annotations

import os
from typing import Any

import httpx


class SyncroError(RuntimeError):
    """Raised when the Syncro API returns a non-2xx response."""

    def __init__(self, status: int, message: str, payload: Any = None):
        super().__init__(f"Syncro API error {status}: {message}")
        self.status = status
        self.payload = payload


class SyncroClient:
    """Async client for the Syncro REST API.

    Auth is a bearer token in the `Authorization` header. Base URL is derived
    from the tenant subdomain — `https://{subdomain}.syncromsp.com/api/v1`.
    """

    def __init__(
        self,
        subdomain: str | None = None,
        api_key: str | None = None,
        timeout: float = 30.0,
    ):
        subdomain = subdomain or os.environ.get("SYNCRO_SUBDOMAIN")
        api_key = api_key or os.environ.get("SYNCRO_API_KEY")
        if not subdomain:
            raise RuntimeError(
                "SYNCRO_SUBDOMAIN is not set. Provide your Syncro subdomain "
                "(e.g. 'acme' for acme.syncromsp.com)."
            )
        if not api_key:
            raise RuntimeError(
                "SYNCRO_API_KEY is not set. Generate a token in Syncro under "
                "Admin → API Tokens."
            )

        self._base_url = f"https://{subdomain}.syncromsp.com/api/v1"
        self._client = httpx.AsyncClient(
            base_url=self._base_url,
            timeout=timeout,
            headers={
                "Authorization": f"Bearer {api_key}",
                "Accept": "application/json",
                "Content-Type": "application/json",
                "User-Agent": "syncromsp-mcp/0.1",
            },
        )

    async def aclose(self) -> None:
        await self._client.aclose()

    async def __aenter__(self) -> "SyncroClient":
        return self

    async def __aexit__(self, *exc) -> None:
        await self.aclose()

    async def request(
        self,
        method: str,
        path: str,
        *,
        params: dict[str, Any] | None = None,
        json: dict[str, Any] | None = None,
    ) -> Any:
        # Drop None values so callers can pass kwargs unconditionally.
        if params:
            params = {k: v for k, v in params.items() if v is not None}
        if json:
            json = {k: v for k, v in json.items() if v is not None}

        resp = await self._client.request(method, path, params=params, json=json)
        if resp.status_code >= 400:
            try:
                payload = resp.json()
                message = payload.get("error") or payload.get("message") or resp.text
            except ValueError:
                payload = None
                message = resp.text
            raise SyncroError(resp.status_code, message, payload)

        if resp.status_code == 204 or not resp.content:
            return None
        return resp.json()

    async def get(self, path: str, **params: Any) -> Any:
        return await self.request("GET", path, params=params)

    async def post(self, path: str, **body: Any) -> Any:
        return await self.request("POST", path, json=body)

    async def put(self, path: str, **body: Any) -> Any:
        return await self.request("PUT", path, json=body)

    async def delete(self, path: str) -> Any:
        return await self.request("DELETE", path)
