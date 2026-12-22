from __future__ import annotations

import csv
import io
import os
import time
from typing import Any, Optional
from urllib.parse import quote

import httpx

from app.models import Koi
from app.sample_data import SAMPLE_KOI


def _parse_float(value: Any) -> Optional[float]:
    if value is None:
        return None
    text = str(value).strip().lower().replace("cm", "").strip()
    if not text:
        return None
    try:
        return float(text)
    except ValueError:
        return None


def _split_photo_urls(value: Any) -> list[str]:
    if not value:
        return []
    if isinstance(value, list):
        urls: list[str] = []
        for item in value:
            if isinstance(item, dict) and item.get("url"):
                urls.append(str(item["url"]))
            elif isinstance(item, str) and item.strip():
                urls.append(item.strip())
        return urls
    text = str(value).strip()
    if not text:
        return []
    normalized = text.replace("\r\n", "\n").replace(";", "\n").replace(",", "\n")
    return [line.strip() for line in normalized.splitlines() if line.strip()]


def _normalize_row(raw: dict[str, Any]) -> Optional[Koi]:
    """Map flexible spreadsheet/Airtable column names into a Koi model."""
    lowered = {str(k).strip().lower(): v for k, v in raw.items() if k is not None}

    def pick(*keys: str, default: str = "") -> str:
        for key in keys:
            val = lowered.get(key.lower())
            if val is not None and str(val).strip() != "":
                return str(val).strip()
        return default

    koi_id = pick("koi id", "koi_id", "id", "code")
    if not koi_id:
        return None

    title = pick("title", "name", "tag", default=f"{pick('variety', default='Koi')} {koi_id}")
    photos_raw = (
        lowered.get("photos")
        or lowered.get("photo")
        or lowered.get("images")
        or lowered.get("image")
        or lowered.get("attachments")
    )

    return Koi(
        koi_id=koi_id,
        title=title,
        variety=pick("variety", "type", default="Nishikigoi"),
        breeder=pick("breeder", "farm", default="Niigata Breeder"),
        import_batch=pick("import batch", "import_batch", "batch", "origin"),
        age_class=pick("age class", "age_class", "age", "class"),
        length_cm=_parse_float(
            lowered.get("length (cm)")
            or lowered.get("length_cm")
            or lowered.get("length")
            or lowered.get("size (cm)")
            or lowered.get("size")
        ),
        growth_log=pick("growth log", "growth_log", "measurement history", "history"),
        sex=pick("sex", "gender", default="Unknown"),
        price=pick("price", "asking price", default="Inquire"),
        status=pick("status", "availability", default="Available"),
        photos=_split_photo_urls(photos_raw),
        video_url=pick("video url", "video_url", "video"),
        notes=pick("notes", "description", "remarks"),
        last_updated=pick("last updated", "last_updated", "updated", "updated_at"),
    )


class KoiRepository:
    """Fetches and caches Koi catalog data from Sample, Google Sheets CSV, or Airtable."""

    def __init__(self) -> None:
        self._cache: list[Koi] = []
        self._cache_expires_at: float = 0.0
        self._last_error: Optional[str] = None

    @property
    def data_source(self) -> str:
        return os.getenv("DATA_SOURCE", "sample").strip().lower()

    @property
    def cache_ttl(self) -> int:
        try:
            return max(0, int(os.getenv("CACHE_TTL_SECONDS", "60")))
        except ValueError:
            return 60

    @property
    def last_error(self) -> Optional[str]:
        return self._last_error

    def clear_cache(self) -> None:
        self._cache_expires_at = 0.0

    def list_koi(self, force_refresh: bool = False) -> list[Koi]:
        now = time.time()
        if not force_refresh and self._cache and now < self._cache_expires_at:
            return list(self._cache)

        source = self.data_source
        try:
            if source == "google_sheets":
                items = self._fetch_google_sheets()
            elif source == "airtable":
                items = self._fetch_airtable()
            else:
                items = list(SAMPLE_KOI)
            self._last_error = None
            self._cache = items
            self._cache_expires_at = now + self.cache_ttl
            return list(items)
        except Exception as exc:
            self._last_error = str(exc)
            if self._cache:
                return list(self._cache)
            return list(SAMPLE_KOI)

    def get_koi(self, koi_id: str) -> Optional[Koi]:
        target = koi_id.strip().lower()
        for koi in self.list_koi():
            if koi.koi_id.strip().lower() == target:
                return koi
        return None

    def _fetch_google_sheets(self) -> list[Koi]:
        csv_url = os.getenv("GOOGLE_SHEET_CSV_URL", "").strip()
        if not csv_url:
            raise ValueError("GOOGLE_SHEET_CSV_URL is not configured.")

        with httpx.Client(timeout=15.0, follow_redirects=True) as client:
            response = client.get(csv_url)
            response.raise_for_status()

        reader = csv.DictReader(io.StringIO(response.text))
        items: list[Koi] = []
        for row in reader:
            koi = _normalize_row(row)
            if koi:
                items.append(koi)
        return items

    def _fetch_airtable(self) -> list[Koi]:
        api_key = os.getenv("AIRTABLE_API_KEY", "").strip()
        base_id = os.getenv("AIRTABLE_BASE_ID", "").strip()
        table_name = os.getenv("AIRTABLE_TABLE_NAME", "Koi Catalog").strip()

        if not api_key or not base_id:
            raise ValueError("AIRTABLE_API_KEY and AIRTABLE_BASE_ID must be configured.")

        url = f"https://api.airtable.com/v0/{base_id}/{quote(table_name)}"
        headers = {"Authorization": f"Bearer {api_key}"}
        items: list[Koi] = []
        offset: Optional[str] = None

        with httpx.Client(timeout=15.0) as client:
            while True:
                params = {"pageSize": "100"}
                if offset:
                    params["offset"] = offset
                response = client.get(url, headers=headers, params=params)
                response.raise_for_status()
                payload = response.json()
                for record in payload.get("records", []):
                    fields = dict(record.get("fields", {}))
                    if "Koi ID" not in fields and "koi_id" not in fields:
                        fields.setdefault("Koi ID", record.get("id"))
                    koi = _normalize_row(fields)
                    if koi:
                        items.append(koi)
                offset = payload.get("offset")
                if not offset:
                    break

        return items


def _parse_price_num(value: str) -> Optional[float]:
    raw = (value or "").strip()
    if not raw or raw.lower() in {"inquire", "inquiry", "por", "price on request"}:
        return None
    cleaned = raw.replace(",", "").replace("₹", "").replace("$", "").strip()
    try:
        return float(cleaned)
    except ValueError:
        return None


def filter_koi(
    items: list[Koi],
    *,
    variety: str = "",
    breeder: str = "",
    age: str = "",
    sex: str = "",
    status: str = "",
    min_size: Optional[float] = None,
    max_size: Optional[float] = None,
    min_price: Optional[float] = None,
    max_price: Optional[float] = None,
    q: str = "",
    show_sold: bool = False,
    sort: str = "newest",
) -> list[Koi]:
    result: list[Koi] = []
    q_lower = q.strip().lower()

    for koi in items:
        if not show_sold and not status and koi.is_sold:
            continue
        if variety and koi.variety.lower() != variety.strip().lower():
            continue
        if breeder and koi.breeder.lower() != breeder.strip().lower():
            continue
        if age and koi.age_class.lower() != age.strip().lower():
            continue
        if sex and koi.sex.lower() != sex.strip().lower():
            continue
        if status and koi.status.lower() != status.strip().lower():
            continue
        if min_size is not None and (koi.length_cm is None or koi.length_cm < min_size):
            continue
        if max_size is not None and (koi.length_cm is None or koi.length_cm > max_size):
            continue
        if min_price is not None or max_price is not None:
            p_num = _parse_price_num(koi.price)
            if p_num is None:
                continue
            if min_price is not None and p_num < min_price:
                continue
            if max_price is not None and p_num > max_price:
                continue
        if q_lower:
            haystack = " ".join(
                [
                    koi.koi_id,
                    koi.title,
                    koi.variety,
                    koi.breeder,
                    koi.import_batch,
                    koi.notes,
                ]
            ).lower()
            if q_lower not in haystack:
                continue
        result.append(koi)

    if sort == "size_desc":
        result.sort(key=lambda k: k.length_cm or 0.0, reverse=True)
    elif sort == "size_asc":
        result.sort(key=lambda k: k.length_cm if k.length_cm is not None else 9999.0)
    elif sort == "id":
        result.sort(key=lambda k: k.koi_id)
    else:  # newest
        result.sort(key=lambda k: k.last_updated or "", reverse=True)

    return result
