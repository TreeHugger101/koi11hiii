"""Build a 100% static GitHub Pages bundle in ./docs from the KRL Aqua catalog."""

from __future__ import annotations

import json
import shutil
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DOCS = ROOT / "docs"
KOI_JSON = ROOT / "app" / "koi_100.json"

STATIC_CONFIG_JS = """window.KRL_CONFIG = {
  sellerName: "KRL Aqua",
  sellerTagline: "Hand-selected Japanese Koi from Niigata's premier breeders",
  whatsappNumber: "919876543210",
  contactEmail: "sales@krlaqua.com",
  currency: "₹",
  // Optional: paste your published Google Sheet CSV URL here to load live rows on GitHub Pages
  googleSheetCsvUrl: ""
};
"""

STATIC_DATA_JS = """// Shared static data loader (supports Google Sheet CSV or bundled data/koi.json)
const KRL_DATA = (() => {
  let cachedItems = null;

  function parseCsv(text) {
    const rows = [];
    let cur = [];
    let val = "";
    let inQuotes = false;
    for (let i = 0; i < text.length; i++) {
      const ch = text[i];
      const next = text[i + 1];
      if (inQuotes) {
        if (ch === '"' && next === '"') {
          val += '"';
          i++;
        } else if (ch === '"') {
          inQuotes = false;
        } else {
          val += ch;
        }
      } else if (ch === '"') {
        inQuotes = true;
      } else if (ch === ",") {
        cur.push(val);
        val = "";
      } else if (ch === "\\n" || ch === "\\r") {
        if (ch === "\\r" && next === "\\n") i++;
        cur.push(val);
        if (cur.some((c) => c.trim() !== "")) rows.push(cur);
        cur = [];
        val = "";
      } else {
        val += ch;
      }
    }
    if (val !== "" || cur.length) {
      cur.push(val);
      if (cur.some((c) => c.trim() !== "")) rows.push(cur);
    }
    if (rows.length < 2) return [];
    const headers = rows[0].map((h) => h.trim().toLowerCase());
    return rows.slice(1).map((cols) => {
      const obj = {};
      headers.forEach((h, idx) => {
        obj[h] = (cols[idx] || "").trim();
      });
      const pick = (...keys) => {
        for (const k of keys) {
          if (obj[k]) return obj[k];
        }
        return "";
      };
      const koiId = pick("koi id", "koi_id", "id", "code");
      if (!koiId) return null;
      const lenRaw = pick("length (cm)", "length_cm", "length", "size (cm)", "size");
      const lenNum = parseFloat(lenRaw.replace(/[^0-9.]/g, ""));
      const photosRaw = pick("photos", "photo", "images", "image");
      const photos = photosRaw
        ? photosRaw.split(/[\\n,;]+/).map((s) => s.trim()).filter(Boolean)
        : ["./static/images/koi-placeholder.svg"];
      return {
        koi_id: koiId,
        title: pick("title", "name", "tag") || `${pick("variety") || "Koi"} ${koiId}`,
        variety: pick("variety", "type") || "Nishikigoi",
        breeder: pick("breeder", "farm") || "Niigata Breeder",
        import_batch: pick("import batch", "import_batch", "batch", "origin"),
        age_class: pick("age class", "age_class", "age", "class"),
        length_cm: Number.isFinite(lenNum) ? lenNum : null,
        growth_log: pick("growth log", "growth_log", "measurement history", "history"),
        sex: pick("sex", "gender") || "Unknown",
        price: pick("price", "asking price") || "Inquire",
        status: pick("status", "availability") || "Available",
        photos,
        video_url: pick("video url", "video_url", "video"),
        notes: pick("notes", "description", "remarks"),
        last_updated: pick("last updated", "last_updated", "updated", "updated_at"),
      };
    }).filter(Boolean);
  }

  function normalizePhotoPath(p) {
    if (!p) return "./static/images/koi-placeholder.svg";
    if (p.startsWith("/static/")) return "." + p;
    return p;
  }

  function formatLength(cm) {
    if (cm === null || cm === undefined || cm === "") return "—";
    const n = Number(cm);
    if (!Number.isFinite(n)) return "—";
    return Number.isInteger(n) ? `${n} cm` : `${n.toFixed(1)} cm`;
  }

  function formatPrice(rawPrice, currency) {
    const raw = String(rawPrice || "").trim();
    if (!raw || /^(inquire|inquiry|por|price on request)$/i.test(raw)) {
      return "Price on Request";
    }
    const num = Number(raw.replace(/[,₹$]/g, "").trim());
    if (Number.isFinite(num) && num > 0) {
      return `${currency}${Math.round(num).toLocaleString("en-IN")}`;
    }
    return raw;
  }

  async function loadAll() {
    if (cachedItems) return cachedItems;
    const cfg = window.KRL_CONFIG || {};
    let rawItems = [];
    if (cfg.googleSheetCsvUrl) {
      try {
        const res = await fetch(cfg.googleSheetCsvUrl);
        if (res.ok) rawItems = parseCsv(await res.text());
      } catch (err) {
        console.warn("Google Sheet fetch failed, falling back to bundled data:", err);
      }
    }
    if (!rawItems.length) {
      const res = await fetch("./data/koi.json");
      rawItems = await res.json();
    }
    const currency = cfg.currency || "₹";
    cachedItems = rawItems.map((k) => {
      const photos = (k.photos && k.photos.length ? k.photos : ["./static/images/koi-placeholder.svg"]).map(normalizePhotoPath);
      return {
        ...k,
        photos,
        primary_photo: photos[0],
        formatted_length: formatLength(k.length_cm),
        formatted_price: formatPrice(k.price, currency),
      };
    });
    return cachedItems;
  }

  return { loadAll, formatLength, formatPrice };
})();
"""

INDEX_HTML = """<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1.0" />
  <title>KRL Aqua — Imported Japanese Koi Catalog</title>
  <link rel="preconnect" href="https://fonts.googleapis.com" />
  <link rel="preconnect" href="https://fonts.gstatic.com" crossorigin />
  <link
    href="https://fonts.googleapis.com/css2?family=Cormorant+Garamond:ital,wght@0,500;0,600;0,700;1,500&family=Plus+Jakarta+Sans:wght@400;500;600;700&family=Shippori+Mincho:wght@500;600;700&display=swap"
    rel="stylesheet"
  />
  <link rel="stylesheet" href="./static/css/styles.css" />
  <style>
    @font-face {
      font-family: "Japan Ramen";
      src: url("./static/fonts/JAPAN%20RAMEN.otf") format("opentype");
      font-weight: normal;
      font-style: normal;
      font-display: swap;
    }
  </style>
</head>
<body>
  <header class="site-header">
    <div class="container header-inner">
      <a href="./index.html" class="brand">
        <img src="./static/images/krl-aqua-logo.png" alt="KRL Aqua Logo" class="brand-logo" />
        <span class="brand-text">
          <span class="brand-title" id="brandTitle">KRL Aqua</span>
          <span class="brand-sub">日本直輸入・銘鯉図鑑</span>
        </span>
      </a>
      <nav class="header-nav">
        <a href="./index.html" class="nav-link active">Catalog</a>
        <button id="openWishlistBtn" type="button" class="wishlist-nav-btn">
          <span aria-hidden="true">&#128722;</span>
          <span>Cart</span>
          <span id="wishlistCount" class="wishlist-count-pill">0</span>
        </button>
      </nav>
    </div>
  </header>

  <main>
    <section class="hero-section">
      <div class="sakura-petals" aria-hidden="true">
        <span class="petal"></span><span class="petal"></span><span class="petal"></span>
        <span class="petal"></span><span class="petal"></span><span class="petal"></span>
        <span class="petal"></span><span class="petal"></span><span class="petal"></span>
      </div>

      <svg class="sakura-corner" viewBox="0 0 280 220" fill="none" aria-hidden="true">
        <path d="M270,8 C205,45 150,70 85,130 M180,55 C152,34 130,22 100,16 M135,92 C110,112 75,122 42,118 M220,30 C205,58 196,82 198,108" stroke="#6f5a4b" stroke-width="2.2" stroke-linecap="round"/>
        <g fill="#f4c7ce" stroke="#d58793" stroke-width="0.8">
          <circle cx="182" cy="48" r="10"/><circle cx="195" cy="54" r="9"/><circle cx="176" cy="61" r="8"/><circle cx="190" cy="40" r="8"/>
          <circle cx="102" cy="18" r="9"/><circle cx="89" cy="23" r="8"/><circle cx="98" cy="30" r="7"/>
          <circle cx="84" cy="126" r="11"/><circle cx="98" cy="133" r="9"/><circle cx="74" cy="135" r="8"/>
          <circle cx="48" cy="116" r="9"/><circle cx="36" cy="122" r="8"/>
          <circle cx="198" cy="104" r="9"/><circle cx="209" cy="110" r="8"/><circle cx="191" cy="114" r="7"/>
          <circle cx="236" cy="26" r="9"/><circle cx="248" cy="32" r="8"/>
        </g>
        <g fill="#b83a2d" opacity="0.72">
          <circle cx="184" cy="52" r="2.3"/><circle cx="96" cy="24" r="2.1"/><circle cx="86" cy="130" r="2.4"/><circle cx="42" cy="119" r="2"/><circle cx="199" cy="109" r="2.1"/><circle cx="242" cy="29" r="2"/>
        </g>
      </svg>

      <svg class="sakura-corner-left" viewBox="0 0 220 180" fill="none" aria-hidden="true">
        <path d="M-10,170 C40,135 85,112 135,70 M55,126 C75,142 102,148 128,144 M88,104 C82,80 86,58 98,40" stroke="#6f5a4b" stroke-width="2" stroke-linecap="round"/>
        <g fill="#f4c7ce" stroke="#d58793" stroke-width="0.8">
          <circle cx="132" cy="70" r="10"/><circle cx="144" cy="76" r="8"/><circle cx="125" cy="80" r="8"/>
          <circle cx="122" cy="144" r="9"/><circle cx="134" cy="149" r="8"/>
          <circle cx="96" cy="44" r="9"/><circle cx="107" cy="49" r="8"/>
          <circle cx="45" cy="132" r="9"/><circle cx="56" cy="139" r="8"/>
        </g>
        <g fill="#b83a2d" opacity="0.68">
          <circle cx="134" cy="75" r="2.2"/><circle cx="128" cy="146" r="2"/><circle cx="101" cy="47" r="2"/><circle cx="50" cy="135" r="2"/>
        </g>
      </svg>

      <div class="container hero-frame">
        <div class="hero-content">
          <div class="hero-eyebrow">新潟県産 &bull; NIIGATA &amp; HIROSHIMA IMPORTS</div>
          <h1 class="hero-title">Living Jewels of Japan</h1>
          <p class="hero-subtitle" id="heroTagline">Hand-selected Japanese Koi from Niigata's premier breeders.</p>
          <div style="display: flex; flex-wrap: wrap; gap: 0.75rem;">
            <a href="#catalog" class="btn btn-primary">Explore Collection</a>
          </div>
          <div class="hero-stats">
            <div class="stat-item">
              <span class="stat-value" id="statAvailable">—</span>
              <span class="stat-label">Available Now</span>
            </div>
            <div class="stat-item">
              <span class="stat-value" id="statBreeders">—</span>
              <span class="stat-label">Master Breeders</span>
            </div>
            <div class="stat-item">
              <span class="stat-value" id="statTotal">—</span>
              <span class="stat-label">Catalogued Koi</span>
            </div>
          </div>
        </div>
        <div class="hero-visual">
          <div class="hero-painting-card">
            <img src="./static/images/hero-koi-watercolor.jpg" alt="Antique Japanese watercolor painting of Koi carp swimming among lily pads" />
            <span class="tategaki-badge" aria-hidden="true">日本直輸入錦鯉</span>
            <span class="hero-hanko-stamp" aria-hidden="true">特選</span>
          </div>
        </div>
      </div>
    </section>

    <section id="catalog" class="catalog-section">
      <div class="container">
        <div class="section-heading">
          <div class="section-title-wrap">
            <span class="jp-sub">銘鯉一覧 &bull; INDIVIDUAL SPECIMENS</span>
            <h2>Imported Koi Catalog</h2>
          </div>
          <div class="results-meta">
            Showing <strong id="resultsCount">0</strong> of <strong id="totalVisibleCount">0</strong> Koi
          </div>
        </div>

        <div class="filter-panel">
          <div class="filter-grid">
            <div class="filter-field">
              <label for="filterSearch">Search ID, Breeder, or Notes</label>
              <input id="filterSearch" class="filter-input" type="search" placeholder="e.g. KRL-26-001, Sakai, Showa..." />
            </div>
            <div class="filter-field">
              <label for="filterVariety">Variety (品種)</label>
              <select id="filterVariety" class="filter-select"><option value="">All Varieties</option></select>
            </div>
            <div class="filter-field">
              <label for="filterBreeder">Breeder (生産者)</label>
              <select id="filterBreeder" class="filter-select"><option value="">All Breeders</option></select>
            </div>
            <div class="filter-field">
              <label for="filterSizeRange">Size (体長)</label>
              <select id="filterSizeRange" class="filter-select">
                <option value="">All Sizes</option>
                <option value="0-35">Under 35 cm</option>
                <option value="35-50">35 – 50 cm</option>
                <option value="50-999">50+ cm (Jumbo)</option>
              </select>
            </div>
            <div class="filter-field">
              <label for="filterPriceRange">Price (₹)</label>
              <select id="filterPriceRange" class="filter-select">
                <option value="">All Prices</option>
                <option value="0-15000">Under ₹15,000</option>
                <option value="15000-35000">₹15,000 – ₹35,000</option>
                <option value="35000-9999999">₹35,000+</option>
              </select>
            </div>
            <div class="filter-field">
              <label for="filterSort">Sort By</label>
              <select id="filterSort" class="filter-select">
                <option value="newest">Recently Updated</option>
                <option value="size_desc">Largest First (cm)</option>
                <option value="size_asc">Smallest First (cm)</option>
                <option value="id">Koi ID</option>
              </select>
            </div>
            <div>
              <button id="clearFiltersBtn" type="button" class="btn btn-outline">Reset</button>
            </div>
          </div>

          <div class="filter-footer">
            <label class="toggle-label">
              <input id="toggleShowSold" type="checkbox" />
              Include Sold Koi (完売を表示)
            </label>
            <span style="font-size: 0.8rem; color: var(--sumi-light);">
              Tip: Swipe photos on any card or tap a Koi for full specs &amp; growth log.
            </span>
          </div>
        </div>

        <div id="koiGrid" class="koi-grid"></div>
        <nav id="paginationBar" class="pagination-bar" aria-label="Catalog pages" style="display: none;"></nav>
      </div>
    </section>
  </main>

  <footer class="site-footer">
    <div class="container footer-inner">
      <div><strong>KRL Aqua</strong> — 錦鯉図鑑 &bull; Imported Japanese Nishikigoi</div>
      <div><a href="mailto:sales@krlaqua.com" style="text-decoration: underline;">sales@krlaqua.com</a></div>
    </div>
  </footer>

  <!-- Cart Slide-Over Drawer -->
  <div id="wishlistBackdrop" class="wishlist-backdrop"></div>
  <aside id="wishlistDrawer" class="wishlist-drawer" aria-label="Koi Cart">
    <div class="wishlist-header">
      <h3>Your Koi Cart (お買い物かご)</h3>
      <button id="closeWishlistBtn" type="button" class="btn btn-outline" style="padding: 0.35rem 0.65rem;">Close</button>
    </div>
    <div id="wishlistItemsContainer" class="wishlist-items"></div>
    <div class="wishlist-footer">
      <div id="cartSummaryBox" class="cart-summary" style="display: none;">
        <div class="cart-summary-row"><span>Selected Koi</span><strong id="cartItemCountText">0</strong></div>
        <div class="cart-summary-row cart-summary-total"><span>Estimated Total</span><strong id="cartTotalText">₹0</strong></div>
      </div>
      <a id="wishlistWhatsappBtn" href="#" target="_blank" rel="noopener noreferrer" class="btn btn-sage">Contact KRL Aqua on WhatsApp</a>
      <a id="wishlistEmailBtn" href="#" class="btn btn-outline">Email Cart to KRL Aqua</a>
      <button id="clearWishlistBtn" type="button" class="btn btn-outline" style="font-size: 0.78rem; opacity: 0.8;">Clear Cart</button>
    </div>
  </aside>

  <script src="./config.js"></script>
  <script src="./static/js/data.js"></script>
  <script src="./static/js/wishlist.js"></script>
  <script src="./static/js/static-catalog.js"></script>
</body>
</html>
"""

KOI_DETAIL_HTML = """<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1.0" />
  <title>Koi Details — KRL Aqua</title>
  <link rel="preconnect" href="https://fonts.googleapis.com" />
  <link rel="preconnect" href="https://fonts.gstatic.com" crossorigin />
  <link
    href="https://fonts.googleapis.com/css2?family=Cormorant+Garamond:ital,wght@0,500;0,600;0,700;1,500&family=Plus+Jakarta+Sans:wght@400;500;600;700&family=Shippori+Mincho:wght@500;600;700&display=swap"
    rel="stylesheet"
  />
  <link rel="stylesheet" href="./static/css/styles.css" />
  <style>
    @font-face {
      font-family: "Japan Ramen";
      src: url("./static/fonts/JAPAN%20RAMEN.otf") format("opentype");
      font-weight: normal;
      font-style: normal;
      font-display: swap;
    }
  </style>
</head>
<body>
  <header class="site-header">
    <div class="container header-inner">
      <a href="./index.html" class="brand">
        <img src="./static/images/krl-aqua-logo.png" alt="KRL Aqua Logo" class="brand-logo" />
        <span class="brand-text">
          <span class="brand-title">KRL Aqua</span>
          <span class="brand-sub">日本直輸入・銘鯉図鑑</span>
        </span>
      </a>
      <nav class="header-nav">
        <a href="./index.html" class="nav-link">Catalog</a>
        <button id="openWishlistBtn" type="button" class="wishlist-nav-btn">
          <span aria-hidden="true">&#128722;</span>
          <span>Cart</span>
          <span id="wishlistCount" class="wishlist-count-pill">0</span>
        </button>
      </nav>
    </div>
  </header>

  <main>
    <div class="container" id="detailRoot">
      <div class="empty-state" style="margin: 3rem 0;">Loading Koi details...</div>
    </div>
  </main>

  <footer class="site-footer">
    <div class="container footer-inner">
      <div><strong>KRL Aqua</strong> — 錦鯉図鑑 &bull; Imported Japanese Nishikigoi</div>
      <div><a href="mailto:sales@krlaqua.com" style="text-decoration: underline;">sales@krlaqua.com</a></div>
    </div>
  </footer>

  <!-- Cart Slide-Over Drawer -->
  <div id="wishlistBackdrop" class="wishlist-backdrop"></div>
  <aside id="wishlistDrawer" class="wishlist-drawer" aria-label="Koi Cart">
    <div class="wishlist-header">
      <h3>Your Koi Cart (お買い物かご)</h3>
      <button id="closeWishlistBtn" type="button" class="btn btn-outline" style="padding: 0.35rem 0.65rem;">Close</button>
    </div>
    <div id="wishlistItemsContainer" class="wishlist-items"></div>
    <div class="wishlist-footer">
      <div id="cartSummaryBox" class="cart-summary" style="display: none;">
        <div class="cart-summary-row"><span>Selected Koi</span><strong id="cartItemCountText">0</strong></div>
        <div class="cart-summary-row cart-summary-total"><span>Estimated Total</span><strong id="cartTotalText">₹0</strong></div>
      </div>
      <a id="wishlistWhatsappBtn" href="#" target="_blank" rel="noopener noreferrer" class="btn btn-sage">Contact KRL Aqua on WhatsApp</a>
      <a id="wishlistEmailBtn" href="#" class="btn btn-outline">Email Cart to KRL Aqua</a>
      <button id="clearWishlistBtn" type="button" class="btn btn-outline" style="font-size: 0.78rem; opacity: 0.8;">Clear Cart</button>
    </div>
  </aside>

  <div id="photoLightbox" class="lightbox" role="dialog" aria-modal="true" aria-label="Enlarged Koi photo">
    <img id="lightboxImg" src="" alt="Enlarged Koi" />
  </div>

  <script src="./config.js"></script>
  <script src="./static/js/data.js"></script>
  <script src="./static/js/wishlist.js"></script>
  <script src="./static/js/static-detail.js"></script>
</body>
</html>
"""

STATIC_CATALOG_JS = """const JP_VARIETY_MAP = {
  Kohaku: "紅白 • KOHAKU",
  Showa: "昭和三色 • SHOWA",
  Sanke: "大正三色 • SANKE",
  Tancho: "丹頂 • TANCHO",
  Karashigoi: "芥子鯉 • KARASHIGOI",
  Shusui: "秋翠 • SHUSUI",
  Ogon: "黄金 • OGON",
  Utsurimono: "写り物 • UTSURIMONO",
};

const searchInput = document.getElementById("filterSearch");
const varietySelect = document.getElementById("filterVariety");
const breederSelect = document.getElementById("filterBreeder");
const sizeRangeSelect = document.getElementById("filterSizeRange");
const priceRangeSelect = document.getElementById("filterPriceRange");
const sortSelect = document.getElementById("filterSort");
const showSoldToggle = document.getElementById("toggleShowSold");
const clearBtn = document.getElementById("clearFiltersBtn");
const koiGrid = document.getElementById("koiGrid");
const resultsCount = document.getElementById("resultsCount");
const totalVisibleCountEl = document.getElementById("totalVisibleCount");
const paginationBar = document.getElementById("paginationBar");
const catalogSection = document.getElementById("catalog");

let allKoi = [];
let currentPage = 1;
const PER_PAGE = 12;

function escapeHtml(str) {
  return String(str ?? "")
    .replace(/&/g, "&amp;")
    .replace(/</g, "&lt;")
    .replace(/>/g, "&gt;")
    .replace(/"/g, "&quot;");
}

function parsePriceNum(rawPrice) {
  const raw = String(rawPrice || "").trim();
  if (!raw || /^(inquire|inquiry|por|price on request)$/i.test(raw)) return null;
  const num = Number(raw.replace(/[,₹$]/g, "").trim());
  return Number.isFinite(num) ? num : null;
}

function applyFiltersAndRender(targetPage = 1, scrollToTop = false) {
  currentPage = targetPage;
  const q = (searchInput.value || "").trim().toLowerCase();
  const variety = varietySelect.value;
  const breeder = breederSelect.value;
  const sort = sortSelect.value;
  const showSold = showSoldToggle.checked;

  let minSize = null;
  let maxSize = null;
  if (sizeRangeSelect.value) {
    const [a, b] = sizeRangeSelect.value.split("-").map(Number);
    minSize = a;
    maxSize = b;
  }

  let minPrice = null;
  let maxPrice = null;
  if (priceRangeSelect.value) {
    const [a, b] = priceRangeSelect.value.split("-").map(Number);
    minPrice = a;
    maxPrice = b;
  }

  const filtered = allKoi.filter((k) => {
    if (!showSold && k.status.toLowerCase() === "sold") return false;
    if (variety && k.variety.toLowerCase() !== variety.toLowerCase()) return false;
    if (breeder && k.breeder.toLowerCase() !== breeder.toLowerCase()) return false;
    if (minSize !== null && (k.length_cm === null || k.length_cm < minSize)) return false;
    if (maxSize !== null && (k.length_cm === null || k.length_cm > maxSize)) return false;
    if (minPrice !== null || maxPrice !== null) {
      const p = parsePriceNum(k.price);
      if (p === null) return false;
      if (minPrice !== null && p < minPrice) return false;
      if (maxPrice !== null && p > maxPrice) return false;
    }
    if (q) {
      const hay = `${k.koi_id} ${k.title} ${k.variety} ${k.breeder} ${k.import_batch} ${k.notes}`.toLowerCase();
      if (!hay.includes(q)) return false;
    }
    return true;
  });

  if (sort === "size_desc") {
    filtered.sort((a, b) => (b.length_cm || 0) - (a.length_cm || 0));
  } else if (sort === "size_asc") {
    filtered.sort((a, b) => (a.length_cm ?? 9999) - (b.length_cm ?? 9999));
  } else if (sort === "id") {
    filtered.sort((a, b) => a.koi_id.localeCompare(b.koi_id));
  } else {
    filtered.sort((a, b) => (b.last_updated || "").localeCompare(a.last_updated || ""));
  }

  const totalCount = filtered.length;
  const totalPages = Math.max(1, Math.ceil(totalCount / PER_PAGE));
  if (currentPage > totalPages) currentPage = totalPages;
  const start = (currentPage - 1) * PER_PAGE;
  const pageItems = filtered.slice(start, start + PER_PAGE);

  resultsCount.textContent = String(pageItems.length);
  totalVisibleCountEl.textContent = String(totalCount);

  if (!pageItems.length) {
    koiGrid.innerHTML = `<div class="empty-state" style="grid-column: 1 / -1;"><p style="font-family: var(--font-serif); font-size: 1.35rem; margin: 0 0 0.5rem;">No Koi match your current filters</p><p style="margin: 0;">Try clearing one of the filters or enabling "Include Sold Koi".</p></div>`;
    paginationBar.style.display = "none";
    return;
  }

  koiGrid.innerHTML = pageItems
    .map((koi) => {
      const jpLabel = JP_VARIETY_MAP[koi.variety] || escapeHtml(koi.variety).toUpperCase();
      const statusClass = `status-${escapeHtml(koi.status).toLowerCase()}`;
      const detailUrl = `./koi.html?id=${encodeURIComponent(koi.koi_id)}`;
      const slides = koi.photos
        .map(
          (photo, idx) =>
            `<div class="koi-slide"><a href="${detailUrl}"><img src="${escapeHtml(photo)}" alt="${escapeHtml(koi.title)} photo ${idx + 1}" loading="lazy" decoding="async" /></a></div>`
        )
        .join("");
      const controls =
        koi.photos.length > 1
          ? `<button type="button" class="carousel-arrow carousel-prev" data-carousel-prev aria-label="Previous photo">&#8249;</button>
             <button type="button" class="carousel-arrow carousel-next" data-carousel-next aria-label="Next photo">&#8250;</button>
             <div class="carousel-dots" aria-hidden="true">${koi.photos
               .map((_, idx) => `<button type="button" class="carousel-dot ${idx === 0 ? "active" : ""}" data-carousel-dot="${idx}"></button>`)
               .join("")}</div>`
          : "";

      return `
        <article class="koi-card">
          <div class="koi-card-media">
            <div class="koi-carousel" data-carousel>${slides}</div>
            ${controls}
            <span class="status-badge ${statusClass}">${escapeHtml(koi.status)}</span>
            <span class="koi-id-tag">${escapeHtml(koi.koi_id)}</span>
          </div>
          <div class="koi-card-body">
            <div class="koi-variety-jp">${jpLabel}</div>
            <h3 class="koi-card-title"><a href="${detailUrl}">${escapeHtml(koi.title)}</a></h3>
            <div class="koi-breeder">${escapeHtml(koi.breeder)}</div>
            <div class="koi-specs-row">
              <div class="spec-cell"><span class="spec-label">Length</span><span class="spec-val">${escapeHtml(koi.formatted_length)}</span></div>
              <div class="spec-cell"><span class="spec-label">Age</span><span class="spec-val">${escapeHtml(koi.age_class || "—")}</span></div>
              <div class="spec-cell"><span class="spec-label">Sex</span><span class="spec-val">${escapeHtml(koi.sex)}</span></div>
            </div>
            <div class="koi-card-footer">
              <span class="koi-price">${escapeHtml(koi.formatted_price)}</span>
              <div style="display: flex; gap: 0.45rem; align-items: center;">
                <button type="button" class="btn-wishlist-card" data-wishlist-btn
                  data-koi-id="${escapeHtml(koi.koi_id)}"
                  data-koi-title="${escapeHtml(koi.title)}"
                  data-koi-length="${escapeHtml(koi.formatted_length)}"
                  data-koi-price="${escapeHtml(koi.formatted_price)}"
                  data-koi-photo="${escapeHtml(koi.primary_photo)}">
                  <span>+</span><span data-wishlist-label>Add to Cart</span>
                </button>
                <a href="${detailUrl}" class="btn btn-outline" style="padding: 0.48rem 0.8rem;">View</a>
              </div>
            </div>
          </div>
        </article>`;
    })
    .join("");

  if (totalPages > 1) {
    paginationBar.style.display = "flex";
    const btns = [`<button type="button" class="page-btn" data-page="${currentPage - 1}" ${currentPage <= 1 ? "disabled" : ""}>&laquo; Prev</button>`];
    for (let p = 1; p <= totalPages; p++) {
      btns.push(`<button type="button" class="page-btn ${p === currentPage ? "active" : ""}" data-page="${p}">${p}</button>`);
    }
    btns.push(`<button type="button" class="page-btn" data-page="${currentPage + 1}" ${currentPage >= totalPages ? "disabled" : ""}>Next &raquo;</button>`);
    paginationBar.innerHTML = btns.join("");
  } else {
    paginationBar.style.display = "none";
  }

  if (typeof updateWishlistUI === "function") updateWishlistUI();
  if (scrollToTop && catalogSection) catalogSection.scrollIntoView({ behavior: "smooth", block: "start" });
}

document.addEventListener("click", (e) => {
  const pageBtn = e.target.closest("[data-page]");
  if (pageBtn && !pageBtn.disabled) {
    applyFiltersAndRender(Number(pageBtn.getAttribute("data-page") || 1), true);
    return;
  }
  const prevBtn = e.target.closest("[data-carousel-prev]");
  const nextBtn = e.target.closest("[data-carousel-next]");
  const dotBtn = e.target.closest("[data-carousel-dot]");
  if (prevBtn || nextBtn) {
    const carousel = (prevBtn || nextBtn).closest(".koi-card-media")?.querySelector("[data-carousel]");
    if (carousel) carousel.scrollBy({ left: (prevBtn ? -1 : 1) * carousel.clientWidth, behavior: "smooth" });
  } else if (dotBtn) {
    const carousel = dotBtn.closest(".koi-card-media")?.querySelector("[data-carousel]");
    if (carousel) carousel.scrollTo({ left: Number(dotBtn.getAttribute("data-carousel-dot") || 0) * carousel.clientWidth, behavior: "smooth" });
  }
});

document.addEventListener("DOMContentLoaded", async () => {
  allKoi = await KRL_DATA.loadAll();
  const varieties = [...new Set(allKoi.map((k) => k.variety).filter(Boolean))].sort();
  const breeders = [...new Set(allKoi.map((k) => k.breeder).filter(Boolean))].sort();
  varieties.forEach((v) => varietySelect.insertAdjacentHTML("beforeend", `<option value="${escapeHtml(v)}">${escapeHtml(v)}</option>`));
  breeders.forEach((b) => breederSelect.insertAdjacentHTML("beforeend", `<option value="${escapeHtml(b)}">${escapeHtml(b)}</option>`));

  document.getElementById("statAvailable").textContent = String(allKoi.filter((k) => k.status.toLowerCase() === "available").length);
  document.getElementById("statBreeders").textContent = String(breeders.length);
  document.getElementById("statTotal").textContent = String(allKoi.length);

  [varietySelect, breederSelect, sizeRangeSelect, priceRangeSelect, sortSelect, showSoldToggle].forEach((el) => {
    el.addEventListener("change", () => applyFiltersAndRender(1, false));
  });
  searchInput.addEventListener("input", () => applyFiltersAndRender(1, false));
  clearBtn.addEventListener("click", () => {
    searchInput.value = "";
    varietySelect.value = "";
    breederSelect.value = "";
    sizeRangeSelect.value = "";
    priceRangeSelect.value = "";
    sortSelect.value = "newest";
    showSoldToggle.checked = false;
    applyFiltersAndRender(1, false);
  });

  applyFiltersAndRender(1, false);
});
"""

STATIC_DETAIL_JS = """function escapeHtml(str) {
  return String(str ?? "")
    .replace(/&/g, "&amp;")
    .replace(/</g, "&lt;")
    .replace(/>/g, "&gt;")
    .replace(/"/g, "&quot;");
}

function getEmbedUrl(url) {
  if (!url) return null;
  const yt = url.match(/(?:youtube\\.com\\/watch\\?v=|youtu\\.be\\/)([A-Za-z0-9_-]{6,})/);
  if (yt) return `https://www.youtube.com/embed/${yt[1]}`;
  const vimeo = url.match(/vimeo\\.com\\/(\\d+)/);
  if (vimeo) return `https://player.vimeo.com/video/${vimeo[1]}`;
  return null;
}

document.addEventListener("DOMContentLoaded", async () => {
  const root = document.getElementById("detailRoot");
  const params = new URLSearchParams(window.location.search);
  const koiId = (params.get("id") || "").trim().toLowerCase();
  const allKoi = await KRL_DATA.loadAll();
  const koi = allKoi.find((k) => k.koi_id.toLowerCase() === koiId);

  if (!koi) {
    root.innerHTML = `<div class="empty-state" style="margin: 3rem 0;"><h2>Koi not found</h2><p><a href="./index.html" class="btn btn-primary">Back to Catalog</a></p></div>`;
    return;
  }

  document.title = `${koi.title} (${koi.koi_id}) — KRL Aqua`;
  const cfg = window.KRL_CONFIG || {};
  const waMsg = `Hello ${cfg.sellerName || "KRL Aqua"}, I'm interested in ${koi.koi_id} (${koi.title}, ${koi.formatted_length}, ${koi.breeder}). Link: ${window.location.href}`;
  const waLink = `https://wa.me/${cfg.whatsappNumber || ""}?text=${encodeURIComponent(waMsg)}`;
  const embedUrl = getEmbedUrl(koi.video_url);
  const growthLines = (koi.growth_log || "").replace(/→/g, "->").split(/->|\\n/).map((s) => s.trim()).filter(Boolean);

  root.innerHTML = `
    <nav class="breadcrumb" aria-label="Breadcrumb">
      <a href="./index.html">Catalog (錦鯉一覧)</a><span>/</span><span>${escapeHtml(koi.variety)}</span><span>/</span><strong>${escapeHtml(koi.koi_id)}</strong>
    </nav>
    <div class="detail-layout">
      <div>
        <div class="gallery-main">
          <img id="mainPhoto" src="${escapeHtml(koi.primary_photo)}" alt="${escapeHtml(koi.title)}" />
          ${koi.photos.length > 1 ? `<div class="gallery-thumbs">${koi.photos.map((p, i) => `<button type="button" class="thumb-btn ${i === 0 ? "active" : ""}" data-photo="${escapeHtml(p)}"><img src="${escapeHtml(p)}" alt="View ${i + 1}" /></button>`).join("")}</div>` : ""}
        </div>
        ${embedUrl ? `<div class="video-box"><h3 style="font-family: var(--font-serif); margin: 0 0 0.75rem;">Swimming Video (遊泳動画)</h3><iframe class="video-frame" src="${escapeHtml(embedUrl)}" title="${escapeHtml(koi.title)}" allowfullscreen></iframe></div>` : ""}
      </div>
      <div>
        <div class="detail-card">
          <div class="detail-header">
            <div style="display:flex;align-items:center;justify-content:space-between;gap:0.75rem;">
              <span class="status-badge status-${escapeHtml(koi.status).toLowerCase()}" style="position:static;">${escapeHtml(koi.status)}</span>
              <span style="font-size:0.84rem;font-weight:600;color:var(--sumi-muted);">${escapeHtml(koi.koi_id)}</span>
            </div>
            <h1 class="detail-title">${escapeHtml(koi.title)}</h1>
            <div class="detail-price">${escapeHtml(koi.formatted_price)}</div>
          </div>
          <table class="specs-table"><tbody>
            <tr><th>Variety (品種)</th><td>${escapeHtml(koi.variety)}</td></tr>
            <tr><th>Breeder (生産者)</th><td>${escapeHtml(koi.breeder)}</td></tr>
            <tr><th>Current Length (体長)</th><td>${escapeHtml(koi.formatted_length)}</td></tr>
            <tr><th>Age Class (年齢)</th><td>${escapeHtml(koi.age_class || "—")}</td></tr>
            <tr><th>Sex (性別)</th><td>${escapeHtml(koi.sex)}</td></tr>
            ${koi.import_batch ? `<tr><th>Import Batch (輸入便)</th><td>${escapeHtml(koi.import_batch)}</td></tr>` : ""}
            ${koi.last_updated ? `<tr><th>Last Measured / Updated</th><td>${escapeHtml(koi.last_updated)}</td></tr>` : ""}
          </tbody></table>
          ${growthLines.length ? `<div class="growth-box"><h4>Growth &amp; Measurement Log (成長記録)</h4><ul class="growth-timeline">${growthLines.map((g) => `<li>${escapeHtml(g)}</li>`).join("")}</ul></div>` : ""}
          ${koi.notes ? `<p style="font-size:0.94rem;color:var(--sumi-muted);margin:0 0 1.4rem;">${escapeHtml(koi.notes)}</p>` : ""}
          <div style="display:flex;flex-direction:column;gap:0.75rem;">
            <button type="button" class="btn btn-primary" data-wishlist-btn
              data-koi-id="${escapeHtml(koi.koi_id)}"
              data-koi-title="${escapeHtml(koi.title)}"
              data-koi-length="${escapeHtml(koi.formatted_length)}"
              data-koi-price="${escapeHtml(koi.formatted_price)}"
              data-koi-photo="${escapeHtml(koi.primary_photo)}">
              <span>+</span><span data-wishlist-label>Add to Cart</span>
            </button>
            <a href="${waLink}" target="_blank" rel="noopener noreferrer" class="btn btn-sage">Inquire on WhatsApp about ${escapeHtml(koi.koi_id)}</a>
            <a href="mailto:${escapeHtml(cfg.contactEmail || "")}?subject=${encodeURIComponent("Koi Inquiry: " + koi.koi_id)}" class="btn btn-outline">Email ${escapeHtml(cfg.sellerName || "KRL Aqua")}</a>
          </div>
        </div>
      </div>
    </div>`;

  if (typeof updateWishlistUI === "function") updateWishlistUI();

  const mainPhoto = document.getElementById("mainPhoto");
  const lightbox = document.getElementById("photoLightbox");
  const lightboxImg = document.getElementById("lightboxImg");
  document.querySelectorAll(".thumb-btn").forEach((btn) => {
    btn.addEventListener("click", () => {
      mainPhoto.src = btn.getAttribute("data-photo");
      document.querySelectorAll(".thumb-btn").forEach((b) => b.classList.remove("active"));
      btn.classList.add("active");
    });
  });
  if (mainPhoto && lightbox && lightboxImg) {
    mainPhoto.addEventListener("click", () => {
      lightboxImg.src = mainPhoto.src;
      lightbox.classList.add("open");
    });
    lightbox.addEventListener("click", () => lightbox.classList.remove("open"));
  }
});
"""


def build() -> None:
    if DOCS.exists():
        shutil.rmtree(DOCS)
    DOCS.mkdir(parents=True, exist_ok=True)
    (DOCS / "data").mkdir(parents=True, exist_ok=True)

    # Copy static assets
    shutil.copytree(ROOT / "static", DOCS / "static")

    # Write static data & config
    shutil.copy2(KOI_JSON, DOCS / "data" / "koi.json")
    (DOCS / "config.js").write_text(STATIC_CONFIG_JS, encoding="utf-8")
    (DOCS / "static" / "js" / "data.js").write_text(STATIC_DATA_JS, encoding="utf-8")
    (DOCS / "static" / "js" / "static-catalog.js").write_text(STATIC_CATALOG_JS, encoding="utf-8")
    (DOCS / "static" / "js" / "static-detail.js").write_text(STATIC_DETAIL_JS, encoding="utf-8")

    # Patch wishlist.js detail links for static koi.html?id=...
    wishlist_js = (DOCS / "static" / "js" / "wishlist.js").read_text(encoding="utf-8")
    wishlist_js = wishlist_js.replace(
        "/koi/${encodeURIComponent(item.koi_id)}",
        "./koi.html?id=${encodeURIComponent(item.koi_id)}",
    )
    (DOCS / "static" / "js" / "wishlist.js").write_text(wishlist_js, encoding="utf-8")

    (DOCS / "index.html").write_text(INDEX_HTML, encoding="utf-8")
    (DOCS / "koi.html").write_text(KOI_DETAIL_HTML, encoding="utf-8")
    (DOCS / ".nojekyll").write_text("", encoding="utf-8")
    print("BUILT_STATIC_DOCS_BUNDLE")


if __name__ == "__main__":
    build()
