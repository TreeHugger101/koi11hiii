from __future__ import annotations

import math
import os
import re
from typing import Optional
from urllib.parse import quote

from dotenv import load_dotenv
from fastapi import FastAPI, HTTPException, Query, Request
from fastapi.middleware.gzip import GZipMiddleware
from fastapi.responses import HTMLResponse, JSONResponse
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates

from app.models import Koi
from app.repository import KoiRepository, filter_koi

load_dotenv()

app = FastAPI(title="Imported Koi Carp Catalog")
app.add_middleware(GZipMiddleware, minimum_size=500)


@app.middleware("http")
async def add_static_cache_headers(request: Request, call_next):
    response = await call_next(request)
    if request.url.path.startswith("/static/"):
        response.headers.setdefault("Cache-Control", "public, max-age=86400")
    return response


app.mount("/static", StaticFiles(directory="static"), name="static")
templates = Jinja2Templates(directory="templates")

repo = KoiRepository()


def _site_config() -> dict[str, str]:
    return {
        "seller_name": os.getenv("SELLER_NAME", "KRL Aqua"),
        "seller_tagline": os.getenv(
            "SELLER_TAGLINE",
            "Hand-selected Japanese Koi from Niigata's premier breeders",
        ),
        "whatsapp_number": re.sub(r"\D", "", os.getenv("WHATSAPP_NUMBER", "919876543210")),
        "contact_email": os.getenv("CONTACT_EMAIL", "sales@krlaqua.com"),
        "currency": os.getenv("CURRENCY_SYMBOL", "₹"),
        "data_source": repo.data_source,
    }


def _video_embed_url(url: str) -> Optional[str]:
    if not url:
        return None
    yt_match = re.search(r"(?:youtube\.com/watch\?v=|youtu\.be/)([A-Za-z0-9_-]{6,})", url)
    if yt_match:
        return f"https://www.youtube.com/embed/{yt_match.group(1)}"
    vimeo_match = re.search(r"vimeo\.com/(\d+)", url)
    if vimeo_match:
        return f"https://player.vimeo.com/video/{vimeo_match.group(1)}"
    return None


templates.env.globals["video_embed_url"] = _video_embed_url


def _whatsapp_link(koi: Koi, request: Request, cfg: dict[str, str]) -> str:
    page_url = str(request.url_for("koi_detail", koi_id=koi.koi_id))
    msg = (
        f"Hello {cfg['seller_name']}, I'm interested in {koi.koi_id} "
        f"({koi.title}, {koi.formatted_length}, {koi.breeder}). "
        f"Link: {page_url}"
    )
    return f"https://wa.me/{cfg['whatsapp_number']}?text={quote(msg)}"


@app.get("/", response_class=HTMLResponse)
async def catalog_home(request: Request, page: int = Query(default=1, ge=1)) -> HTMLResponse:
    all_koi = repo.list_koi()
    cfg = _site_config()

    varieties = sorted({k.variety for k in all_koi if k.variety})
    breeders = sorted({k.breeder for k in all_koi if k.breeder})
    ages = sorted({k.age_class for k in all_koi if k.age_class})
    available_count = sum(1 for k in all_koi if k.status.lower() == "available")

    per_page = 12
    visible_koi = filter_koi(all_koi, show_sold=False, sort="newest")
    total_visible = len(visible_koi)
    total_pages = max(1, math.ceil(total_visible / per_page))
    current_page = min(page, total_pages)
    start = (current_page - 1) * per_page
    page_koi = visible_koi[start : start + per_page]

    return templates.TemplateResponse(
        request=request,
        name="catalog.html",
        context={
            "cfg": cfg,
            "koi_list": page_koi,
            "current_page": current_page,
            "total_pages": total_pages,
            "per_page": per_page,
            "total_visible_count": total_visible,
            "total_count": len(all_koi),
            "available_count": available_count,
            "varieties": varieties,
            "breeders": breeders,
            "ages": ages,
            "sync_error": repo.last_error,
        },
    )


@app.get("/koi/{koi_id}", response_class=HTMLResponse, name="koi_detail")
async def koi_detail(request: Request, koi_id: str) -> HTMLResponse:
    koi = repo.get_koi(koi_id)
    if not koi:
        raise HTTPException(status_code=404, detail=f"Koi '{koi_id}' not found")

    cfg = _site_config()
    embed_url = _video_embed_url(koi.video_url)
    wa_link = _whatsapp_link(koi, request, cfg)

    return templates.TemplateResponse(
        request=request,
        name="detail.html",
        context={
            "cfg": cfg,
            "koi": koi,
            "embed_url": embed_url,
            "wa_link": wa_link,
        },
    )


@app.get("/setup", response_class=HTMLResponse)
async def seller_setup(request: Request) -> HTMLResponse:
    cfg = _site_config()
    return templates.TemplateResponse(
        request=request,
        name="setup.html",
        context={
            "cfg": cfg,
            "sync_error": repo.last_error,
        },
    )


@app.get("/api/koi")
async def api_list_koi(
    variety: str = "",
    breeder: str = "",
    age: str = "",
    sex: str = "",
    status: str = "",
    min_size: Optional[float] = Query(default=None),
    max_size: Optional[float] = Query(default=None),
    min_price: Optional[float] = Query(default=None),
    max_price: Optional[float] = Query(default=None),
    q: str = "",
    show_sold: bool = False,
    sort: str = "newest",
    page: Optional[int] = Query(default=None, ge=1),
    per_page: int = Query(default=12, ge=1, le=100),
) -> JSONResponse:
    cfg = _site_config()
    all_koi = repo.list_koi()
    filtered = filter_koi(
        all_koi,
        variety=variety,
        breeder=breeder,
        age=age,
        sex=sex,
        status=status,
        min_size=min_size,
        max_size=max_size,
        min_price=min_price,
        max_price=max_price,
        q=q,
        show_sold=show_sold,
        sort=sort,
    )
    total_count = len(filtered)
    total_pages = max(1, math.ceil(total_count / per_page))
    current_page = min(page, total_pages) if page is not None else 1
    if page is not None:
        start = (current_page - 1) * per_page
        paged_items = filtered[start : start + per_page]
    else:
        paged_items = filtered

    return JSONResponse(
        {
            "count": total_count,
            "page": current_page,
            "per_page": per_page,
            "total_pages": total_pages,
            "data_source": cfg["data_source"],
            "sync_error": repo.last_error,
            "items": [
                {
                    **k.model_dump(),
                    "primary_photo": k.primary_photo,
                    "formatted_length": k.formatted_length,
                    "formatted_price": k.formatted_price(cfg["currency"]),
                }
                for k in paged_items
            ],
        }
    )


@app.post("/api/refresh")
async def api_refresh_catalog() -> JSONResponse:
    repo.clear_cache()
    items = repo.list_koi(force_refresh=True)
    return JSONResponse(
        {
            "status": "refreshed",
            "count": len(items),
            "data_source": repo.data_source,
            "sync_error": repo.last_error,
        }
    )
