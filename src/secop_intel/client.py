from __future__ import annotations

import httpx

from .config import settings
from .models import Contract


class SecopClient:
    """Thin SODA (Socrata) query client for the SECOP contracts dataset.

    Builds a SoQL query from filters and returns typed Contract rows. The API is
    public; an app token only raises the rate limit, so it is optional.
    """

    def __init__(self, token: str | None = None, timeout: float = 30.0) -> None:
        self._url = settings.dataset_url
        self._token = token or settings.app_token
        self._timeout = timeout

    def _headers(self) -> dict:
        if self._token:
            return {"X-App-Token": self._token}
        return {}

    def fetch(
        self,
        departamento: str | None = None,
        sector: str | None = None,
        categoria: str | None = None,
        since: str | None = None,
        limit: int = 1000,
    ) -> list[Contract]:
        where = self._build_where(departamento, sector, categoria, since)
        params = {"$limit": str(limit), "$order": "fecha_de_firma DESC"}
        if where:
            params["$where"] = where
        resp = httpx.get(self._url, params=params, headers=self._headers(), timeout=self._timeout)
        resp.raise_for_status()
        return [Contract.from_record(row) for row in resp.json()]

    @staticmethod
    def _build_where(
        departamento: str | None,
        sector: str | None,
        categoria: str | None,
        since: str | None,
    ) -> str:
        clauses: list[str] = []
        if departamento:
            clauses.append(f"upper(departamento) like upper('%{_escape(departamento)}%')")
        if sector:
            clauses.append(f"upper(sector) like upper('%{_escape(sector)}%')")
        if categoria:
            clauses.append(f"codigo_de_categoria_principal like '%{_escape(categoria)}%'")
        if since:
            clauses.append(f"fecha_de_firma >= '{_escape(since)}'")
        return " AND ".join(clauses)


def _escape(value: str) -> str:
    return value.replace("'", "''")
