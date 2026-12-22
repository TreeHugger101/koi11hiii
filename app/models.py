from __future__ import annotations

from typing import Optional
from pydantic import BaseModel, Field


class Koi(BaseModel):
    """Represents a single individual imported Koi carp in the catalog."""

    koi_id: str = Field(..., description="Permanent unique ID, e.g. KOI-26-001")
    title: str
    variety: str
    breeder: str
    import_batch: str = ""
    age_class: str = ""
    length_cm: Optional[float] = None
    growth_log: str = ""
    sex: str = "Unknown"
    price: str = "Inquire"
    status: str = "Available"
    photos: list[str] = Field(default_factory=list)
    video_url: str = ""
    notes: str = ""
    last_updated: str = ""

    @property
    def primary_photo(self) -> str:
        """Return the main thumbnail photo or a fallback placeholder."""
        return self.photos[0] if self.photos else "/static/images/koi-placeholder.svg"

    @property
    def is_sold(self) -> bool:
        return self.status.strip().lower() == "sold"

    @property
    def formatted_length(self) -> str:
        if self.length_cm is None:
            return "—"
        if self.length_cm.is_integer():
            return f"{int(self.length_cm)} cm"
        return f"{self.length_cm:.1f} cm"

    def formatted_price(self, currency: str = "$") -> str:
        raw = (self.price or "").strip()
        if not raw or raw.lower() in {"inquire", "inquiry", "por", "price on request"}:
            return "Price on Request"
        try:
            amount = float(raw.replace(",", "").replace(currency, "").strip())
            if amount.is_integer():
                return f"{currency}{int(amount):,}"
            return f"{currency}{amount:,.2f}"
        except ValueError:
            return raw

    @property
    def growth_entries(self) -> list[str]:
        """Split growth log by '->' or newlines for clean timeline display."""
        if not self.growth_log:
            return []
        text = self.growth_log.replace("→", "->")
        if "\n" in text:
            return [line.strip() for line in text.splitlines() if line.strip()]
        if "->" in text:
            return [part.strip() for part in text.split("->") if part.strip()]
        return [text.strip()]
