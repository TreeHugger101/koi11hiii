const JP_VARIETY_MAP = {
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
