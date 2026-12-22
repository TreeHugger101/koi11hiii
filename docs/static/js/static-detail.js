function escapeHtml(str) {
  return String(str ?? "")
    .replace(/&/g, "&amp;")
    .replace(/</g, "&lt;")
    .replace(/>/g, "&gt;")
    .replace(/"/g, "&quot;");
}

function getEmbedUrl(url) {
  if (!url) return null;
  const yt = url.match(/(?:youtube\.com\/watch\?v=|youtu\.be\/)([A-Za-z0-9_-]{6,})/);
  if (yt) return `https://www.youtube.com/embed/${yt[1]}`;
  const vimeo = url.match(/vimeo\.com\/(\d+)/);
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
  const growthLines = (koi.growth_log || "").replace(/→/g, "->").split(/->|\n/).map((s) => s.trim()).filter(Boolean);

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
