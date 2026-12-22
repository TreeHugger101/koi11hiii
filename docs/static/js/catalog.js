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

let debounceTimer = null;
let currentPage = 1;
const PER_PAGE = 12;

function escapeHtml(str) {
  return String(str ?? "")
    .replace(/&/g, "&amp;")
    .replace(/</g, "&lt;")
    .replace(/>/g, "&gt;")
    .replace(/"/g, "&quot;");
}

function renderPagination(page, totalPages) {
  if (!paginationBar) return;
  if (totalPages <= 1) {
    paginationBar.style.display = "none";
    paginationBar.innerHTML = "";
    return;
  }

  paginationBar.style.display = "flex";
  const buttons = [];
  buttons.push(
    `<button type="button" class="page-btn" data-page="${page - 1}" ${page <= 1 ? "disabled" : ""}>&laquo; Prev</button>`
  );

  for (let p = 1; p <= totalPages; p++) {
    buttons.push(
      `<button type="button" class="page-btn ${p === page ? "active" : ""}" data-page="${p}">${p}</button>`
    );
  }

  buttons.push(
    `<button type="button" class="page-btn" data-page="${page + 1}" ${page >= totalPages ? "disabled" : ""}>Next &raquo;</button>`
  );
  paginationBar.innerHTML = buttons.join("");
}

function renderCards(items, totalCount, page, totalPages) {
  resultsCount.textContent = String(items.length);
  if (totalVisibleCountEl) totalVisibleCountEl.textContent = String(totalCount);

  if (!items.length) {
    koiGrid.innerHTML = `
      <div class="empty-state" style="grid-column: 1 / -1;">
        <p style="font-family: var(--font-serif); font-size: 1.35rem; margin: 0 0 0.5rem;">
          No Koi match your current filters
        </p>
        <p style="margin: 0;">Try clearing one of the filters or enabling "Include Sold Koi".</p>
      </div>
    `;
    renderPagination(1, 1);
    return;
  }

  koiGrid.innerHTML = items
    .map((koi) => {
      const jpLabel = JP_VARIETY_MAP[koi.variety] || escapeHtml(koi.variety).toUpperCase();
      const statusClass = `status-${escapeHtml(koi.status).toLowerCase()}`;
      const photos = koi.photos && koi.photos.length ? koi.photos : [koi.primary_photo];
      const totalSlides = photos.length;

      const photoSlides = photos
        .map(
          (photo, idx) => `
          <div class="koi-slide">
            <a href="/koi/${encodeURIComponent(koi.koi_id)}">
              <img src="${escapeHtml(photo)}" alt="${escapeHtml(koi.title)} photo ${idx + 1}" loading="lazy" decoding="async" />
            </a>
          </div>
        `
        )
        .join("");

      const navControls =
        totalSlides > 1
          ? `
          <button type="button" class="carousel-arrow carousel-prev" data-carousel-prev aria-label="Previous photo">&#8249;</button>
          <button type="button" class="carousel-arrow carousel-next" data-carousel-next aria-label="Next photo">&#8250;</button>
          <div class="carousel-dots" aria-hidden="true">
            ${photos
              .map(
                (_, idx) =>
                  `<button type="button" class="carousel-dot ${idx === 0 ? "active" : ""}" data-carousel-dot="${idx}"></button>`
              )
              .join("")}
          </div>
        `
          : "";

      return `
        <article class="koi-card">
          <div class="koi-card-media">
            <div class="koi-carousel" data-carousel>
              ${photoSlides}
            </div>
            ${navControls}
            <span class="status-badge ${statusClass}">${escapeHtml(koi.status)}</span>
            <span class="koi-id-tag">${escapeHtml(koi.koi_id)}</span>
          </div>
          <div class="koi-card-body">
            <div class="koi-variety-jp">${jpLabel}</div>
            <h3 class="koi-card-title">
              <a href="/koi/${encodeURIComponent(koi.koi_id)}">${escapeHtml(koi.title)}</a>
            </h3>
            <div class="koi-breeder">${escapeHtml(koi.breeder)}</div>
            <div class="koi-specs-row">
              <div class="spec-cell">
                <span class="spec-label">Length</span>
                <span class="spec-val">${escapeHtml(koi.formatted_length)}</span>
              </div>
              <div class="spec-cell">
                <span class="spec-label">Age</span>
                <span class="spec-val">${escapeHtml(koi.age_class || "—")}</span>
              </div>
              <div class="spec-cell">
                <span class="spec-label">Sex</span>
                <span class="spec-val">${escapeHtml(koi.sex)}</span>
              </div>
            </div>
            <div class="koi-card-footer">
              <span class="koi-price">${escapeHtml(koi.formatted_price)}</span>
              <div style="display: flex; gap: 0.45rem; align-items: center;">
                <button
                  type="button"
                  class="btn-wishlist-card"
                  data-wishlist-btn
                  data-koi-id="${escapeHtml(koi.koi_id)}"
                  data-koi-title="${escapeHtml(koi.title)}"
                  data-koi-length="${escapeHtml(koi.formatted_length)}"
                  data-koi-price="${escapeHtml(koi.formatted_price)}"
                  data-koi-photo="${escapeHtml(koi.primary_photo)}"
                >
                  <span>+</span>
                  <span data-wishlist-label>Add to Cart</span>
                </button>
                <a href="/koi/${encodeURIComponent(koi.koi_id)}" class="btn btn-outline" style="padding: 0.48rem 0.8rem;">View</a>
              </div>
            </div>
          </div>
        </article>
      `;
    })
    .join("");

  renderPagination(page, totalPages);
  bindCarouselScrollListeners();
  if (typeof updateWishlistUI === "function") {
    updateWishlistUI();
  }
}

async function fetchFilteredKoi(targetPage = 1, scrollToTop = false) {
  currentPage = targetPage;
  const params = new URLSearchParams();
  if (searchInput.value.trim()) params.set("q", searchInput.value.trim());
  if (varietySelect.value) params.set("variety", varietySelect.value);
  if (breederSelect.value) params.set("breeder", breederSelect.value);

  if (sizeRangeSelect && sizeRangeSelect.value) {
    const [minS, maxS] = sizeRangeSelect.value.split("-");
    if (minS) params.set("min_size", minS);
    if (maxS) params.set("max_size", maxS);
  }
  if (priceRangeSelect && priceRangeSelect.value) {
    const [minP, maxP] = priceRangeSelect.value.split("-");
    if (minP) params.set("min_price", minP);
    if (maxP) params.set("max_price", maxP);
  }

  if (sortSelect.value) params.set("sort", sortSelect.value);
  if (showSoldToggle.checked) params.set("show_sold", "true");
  params.set("page", String(currentPage));
  params.set("per_page", String(PER_PAGE));

  const res = await fetch(`/api/koi?${params.toString()}`);
  if (!res.ok) return;
  const data = await res.json();
  renderCards(data.items || [], data.count || 0, data.page || 1, data.total_pages || 1);
  if (scrollToTop && catalogSection) {
    catalogSection.scrollIntoView({ behavior: "smooth", block: "start" });
  }
}

function scheduleFetch() {
  clearTimeout(debounceTimer);
  debounceTimer = setTimeout(() => fetchFilteredKoi(1, false), 180);
}

[varietySelect, breederSelect, sizeRangeSelect, priceRangeSelect, sortSelect, showSoldToggle].forEach((el) => {
  if (el) el.addEventListener("change", () => fetchFilteredKoi(1, false));
});

if (searchInput) {
  searchInput.addEventListener("input", scheduleFetch);
}

if (clearBtn) {
  clearBtn.addEventListener("click", () => {
    searchInput.value = "";
    varietySelect.value = "";
    breederSelect.value = "";
    if (sizeRangeSelect) sizeRangeSelect.value = "";
    if (priceRangeSelect) priceRangeSelect.value = "";
    sortSelect.value = "newest";
    showSoldToggle.checked = false;
    fetchFilteredKoi(1, false);
  });
}

// ==========================================================================
// Card Swipe Photo Carousel & Numbered Pagination
// ==========================================================================
function syncCarouselDots(carousel) {
  const media = carousel.closest(".koi-card-media");
  if (!media || !carousel.clientWidth) return;
  const idx = Math.round(carousel.scrollLeft / carousel.clientWidth);
  media.querySelectorAll("[data-carousel-dot]").forEach((dot, i) => {
    dot.classList.toggle("active", i === idx);
  });
}

function bindCarouselScrollListeners() {
  document.querySelectorAll("[data-carousel]").forEach((carousel) => {
    if (carousel.dataset.scrollBound) return;
    carousel.dataset.scrollBound = "1";
    let t = null;
    carousel.addEventListener(
      "scroll",
      () => {
        clearTimeout(t);
        t = setTimeout(() => syncCarouselDots(carousel), 60);
      },
      { passive: true }
    );
  });
}

document.addEventListener("click", (e) => {
  const pageBtn = e.target.closest("[data-page]");
  if (pageBtn && !pageBtn.disabled) {
    const nextP = Number(pageBtn.getAttribute("data-page") || 1);
    if (nextP >= 1) fetchFilteredKoi(nextP, true);
    return;
  }

  const prevBtn = e.target.closest("[data-carousel-prev]");
  const nextBtn = e.target.closest("[data-carousel-next]");
  const dotBtn = e.target.closest("[data-carousel-dot]");

  if (prevBtn || nextBtn) {
    const media = (prevBtn || nextBtn).closest(".koi-card-media");
    const carousel = media?.querySelector("[data-carousel]");
    if (carousel) {
      const dir = prevBtn ? -1 : 1;
      carousel.scrollBy({ left: dir * carousel.clientWidth, behavior: "smooth" });
    }
    return;
  }

  if (dotBtn) {
    const media = dotBtn.closest(".koi-card-media");
    const carousel = media?.querySelector("[data-carousel]");
    const idx = Number(dotBtn.getAttribute("data-carousel-dot") || 0);
    if (carousel) {
      carousel.scrollTo({ left: idx * carousel.clientWidth, behavior: "smooth" });
    }
  }
});

document.addEventListener("DOMContentLoaded", bindCarouselScrollListeners);
