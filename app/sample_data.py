import json
from pathlib import Path

from app.models import Koi

_DATA_FILE = Path(__file__).resolve().parent / "koi_100.json"

with _DATA_FILE.open("r", encoding="utf-8") as f:
    _RAW_RECORDS = json.load(f)

SAMPLE_KOI: list[Koi] = [Koi(**record) for record in _RAW_RECORDS]
