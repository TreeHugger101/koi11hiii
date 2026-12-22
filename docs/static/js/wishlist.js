const CART_STORAGE_KEY = "krl_aqua_wishlist_v1";

function getWishlist() {
  try {
    const raw = localStorage.getItem(CART_STORAGE_KEY);
    return raw ? JSON.parse(raw) : [];
  } catch {
    return [];
  }
}

function saveWishlist(items) {
  localStorage.setItem(CART_STORAGE_KEY, JSON.stringify(items));
  updateWishlistUI();
}

function isInWishlist(koiId) {
  return getWishlist().some((item) => item.koi_id === koiId);
}

function toggleWishlistItem(item) {
  const list = getWishlist();
  const idx = list.findIndex((x) => x.koi_id === item.koi_id);
  if (idx >= 0) {
    list.splice(idx, 1);
  } else {
    list.push(item);
  }
  saveWishlist(list);
}

function removeFromWishlist(koiId) {
  const list = getWishlist().filter((x) => x.koi_id !== koiId);
  saveWishlist(list);
}

function clearWishlist() {
  saveWishlist([]);
}

function openWishlistDrawer() {
  const drawer = document.getElementById("wishlistDrawer");
  const backdrop = document.getElementById("wishlistBackdrop");
  if (drawer) drawer.classList.add("open");
  if (backdrop) backdrop.classList.add("open");
}

function closeWishlistDrawer() {
  const drawer = document.getElementById("wishlistDrawer");
  const backdrop = document.getElementById("wishlistBackdrop");
  if (drawer) drawer.classList.remove("open");
  if (backdrop) backdrop.classList.remove("open");
}

function parseNumericPrice(priceStr) {
  const raw = String(priceStr || "").trim();
  if (!raw || /inquire|inquiry|request|por/i.test(raw)) return null;
  const cleaned = raw.replace(/[^0-9.]/g, "");
  if (!cleaned) return null;
  const num = Number(cleaned);
  return Number.isFinite(num) ? num : null;
}

function computeCartSummary(list) {
  const cfg = window.KRL_CONFIG || { currency: "₹" };
  const currency = cfg.currency || "₹";
  let subtotal = 0;
  let inquiryCount = 0;

  list.forEach((item) => {
    const val = parseNumericPrice(item.price);
    if (val === null) {
      inquiryCount += 1;
    } else {
      subtotal += val;
    }
  });

  const formattedSubtotal = `${currency}${Math.round(subtotal).toLocaleString("en-IN")}`;
  let totalDisplay = formattedSubtotal;
  if (subtotal === 0 && inquiryCount > 0) {
    totalDisplay = "Price on Request";
  } else if (inquiryCount > 0) {
    totalDisplay = `${formattedSubtotal} + ${inquiryCount} on request`;
  }

  return { subtotal, inquiryCount, totalDisplay, count: list.length };
}

function buildWishlistInquiryText(list, summary) {
  const cfg = window.KRL_CONFIG || { sellerName: "KRL Aqua" };
  const lines = [
    `Hello ${cfg.sellerName}, I would like to inquire about the following Koi in my cart:`,
    "",
  ];
  list.forEach((item, index) => {
    const url = `${window.location.origin}./koi.html?id=${encodeURIComponent(item.koi_id)}`;
    lines.push(
      `${index + 1}. ${item.koi_id} — ${item.title} (${item.length || "—"}, ${item.price || "Inquire"}) - ${url}`
    );
  });
  lines.push("");
  lines.push(`Total Koi: ${summary.count}`);
  lines.push(`Estimated Total: ${summary.totalDisplay}`);
  return lines.join("\n");
}

function updateWishlistUI() {
  const list = getWishlist();
  const countEl = document.getElementById("wishlistCount");
  if (countEl) countEl.textContent = String(list.length);

  // Sync all Add to Cart buttons on the page
  document.querySelectorAll("[data-wishlist-btn]").forEach((btn) => {
    const koiId = btn.getAttribute("data-koi-id");
    const saved = isInWishlist(koiId);
    btn.classList.toggle("saved", saved);
    const labelEl = btn.querySelector("[data-wishlist-label]");
    if (labelEl) {
      labelEl.textContent = saved ? "In Cart ✓" : "Add to Cart";
    }
  });

  // Render cart drawer items & totals
  const container = document.getElementById("wishlistItemsContainer");
  const summaryBox = document.getElementById("cartSummaryBox");
  const countTextEl = document.getElementById("cartItemCountText");
  const totalTextEl = document.getElementById("cartTotalText");
  const waBtn = document.getElementById("wishlistWhatsappBtn");
  const emailBtn = document.getElementById("wishlistEmailBtn");
  const clearBtn = document.getElementById("clearWishlistBtn");
  if (!container) return;

  if (!list.length) {
    container.innerHTML = `
      <div class="empty-state" style="padding: 2.25rem 1rem;">
        <p style="font-family: var(--font-serif); font-size: 1.2rem; margin: 0 0 0.4rem;">Your Cart is Empty</p>
        <p style="font-size: 0.85rem; margin: 0;">Add individual Koi to your cart to see your total and contact KRL Aqua directly.</p>
      </div>
    `;
    if (summaryBox) summaryBox.style.display = "none";
    if (waBtn) waBtn.style.display = "none";
    if (emailBtn) emailBtn.style.display = "none";
    if (clearBtn) clearBtn.style.display = "none";
    return;
  }

  const summary = computeCartSummary(list);

  container.innerHTML = list
    .map(
      (item) => `
      <div class="wishlist-item">
        <a href="./koi.html?id=${encodeURIComponent(item.koi_id)}">
          <img src="${item.photo}" alt="${item.title}" />
        </a>
        <div>
          <div style="font-size: 0.72rem; font-weight: 700; color: var(--vermilion);">${item.koi_id}</div>
          <a href="./koi.html?id=${encodeURIComponent(item.koi_id)}" style="font-family: var(--font-serif); font-weight: 700; font-size: 1.05rem; display: block; line-height: 1.2;">
            ${item.title}
          </a>
          <div style="font-size: 0.82rem; color: var(--sumi-muted); margin-top: 0.2rem;">
            ${item.length || "—"} &bull; <strong>${item.price || "Inquire"}</strong>
          </div>
        </div>
        <button
          type="button"
          class="btn btn-outline"
          style="padding: 0.35rem 0.6rem; font-size: 0.76rem;"
          onclick="removeFromWishlist('${item.koi_id.replace(/'/g, "\\'")}')"
          aria-label="Remove ${item.koi_id}"
        >
          Remove
        </button>
      </div>
    `
    )
    .join("");

  if (summaryBox) summaryBox.style.display = "flex";
  if (countTextEl) countTextEl.textContent = `${summary.count} Koi`;
  if (totalTextEl) totalTextEl.textContent = summary.totalDisplay;

  const cfg = window.KRL_CONFIG || {};
  const msg = buildWishlistInquiryText(list, summary);
  if (waBtn) {
    waBtn.style.display = "inline-flex";
    waBtn.href = `https://wa.me/${cfg.whatsappNumber || ""}?text=${encodeURIComponent(msg)}`;
  }
  if (emailBtn) {
    emailBtn.style.display = "inline-flex";
    emailBtn.href = `mailto:${cfg.contactEmail || ""}?subject=${encodeURIComponent(
      `Koi Cart Inquiry (${summary.count} Koi — ${summary.totalDisplay})`
    )}&body=${encodeURIComponent(msg)}`;
  }
  if (clearBtn) clearBtn.style.display = "inline-flex";
}

document.addEventListener("click", (e) => {
  const btn = e.target.closest("[data-wishlist-btn]");
  if (!btn) return;
  toggleWishlistItem({
    koi_id: btn.getAttribute("data-koi-id"),
    title: btn.getAttribute("data-koi-title"),
    length: btn.getAttribute("data-koi-length"),
    price: btn.getAttribute("data-koi-price"),
    photo: btn.getAttribute("data-koi-photo"),
  });
});

document.addEventListener("DOMContentLoaded", () => {
  const openBtn = document.getElementById("openWishlistBtn");
  const closeBtn = document.getElementById("closeWishlistBtn");
  const backdrop = document.getElementById("wishlistBackdrop");
  const clearBtn = document.getElementById("clearWishlistBtn");

  if (openBtn) openBtn.addEventListener("click", openWishlistDrawer);
  if (closeBtn) closeBtn.addEventListener("click", closeWishlistDrawer);
  if (backdrop) backdrop.addEventListener("click", closeWishlistDrawer);
  if (clearBtn) clearBtn.addEventListener("click", clearWishlist);

  updateWishlistUI();
});
