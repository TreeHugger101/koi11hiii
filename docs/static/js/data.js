// Shared static data loader (supports Google Sheet CSV or bundled data/koi.json)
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
      } else if (ch === "\n" || ch === "\r") {
        if (ch === "\r" && next === "\n") i++;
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
        ? photosRaw.split(/[\n,;]+/).map((s) => s.trim()).filter(Boolean)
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
