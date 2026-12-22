import json
import os
import random

os.makedirs("static/images/koi/tub", exist_ok=True)

VARIETIES = [
    ("Kohaku", "#f8fafc", ["#dc2626"], "#f1f5f9", False),
    ("Showa", "#f8fafc", ["#dc2626", "#171717"], "#e2e8f0", False),
    ("Sanke", "#f8fafc", ["#ea580c", "#18181b"], "#f8fafc", False),
    ("Tancho", "#f8fafc", ["#dc2626"], "#f8fafc", False),
    ("Tancho Goshiki", "#94a3b8", ["#dc2626"], "#cbd5e1", True),
    ("Ki Utsuri", "#18181b", ["#eab308"], "#eab308", False),
    ("Hi Utsuri", "#18181b", ["#ea580c"], "#f97316", False),
    ("Shiro Utsuri", "#18181b", ["#f8fafc"], "#f8fafc", False),
    ("Yamabuki Ogon", "#facc15", ["#fde047"], "#fef08a", True),
    ("Platinum Ogon", "#f1f5f9", ["#ffffff"], "#ffffff", True),
    ("Ginrin Chagoi", "#784421", ["#9a5b2d"], "#854d27", True),
    ("Karashigoi", "#eab308", ["#facc15"], "#fef08a", False),
    ("Shusui", "#93c5fd", ["#ef4444"], "#e0f2fe", False),
    ("Asagi", "#64748b", ["#ea580c"], "#fb923c", True),
    ("Kujaku", "#f8fafc", ["#ea580c", "#94a3b8"], "#f8fafc", True),
    ("Goromo", "#f8fafc", ["#9f1239"], "#f1f5f9", False),
    ("Ochiba Shigure", "#94a3b8", ["#92400e"], "#cbd5e1", False),
    ("Kumonryu", "#f8fafc", ["#18181b"], "#e2e8f0", False),
]

BREEDERS = [
    "Marusei Koi Farm",
    "Aoki Koi Farm",
    "Sakai Fish Farm",
    "Dainichi Koi Farm",
    "Momotaro Koi Farm",
    "Otsuka Koi Farm",
    "Torazo Koi Farm",
    "Marudoh Koi Farm",
    "Isa Koi Farm",
    "Omosako Koi Farm",
    "Konishi Koi Farm",
    "Shinoda Koi Farm",
]

BATCHES = [
    "Niigata Autumn 2026",
    "Niigata Winter 2026",
    "Hiroshima Autumn 2026",
    "Okayama Selection 2026",
]


def make_blue_tub_svg(idx: int, rng: random.Random, variety: str, base_col: str, spot_cols: list[str], fin_col: str, metallic: bool) -> str:
    # Vertical orientation: head at bottom (y ~ +130), tail at top (y ~ -145) like reference photo
    tilt = rng.uniform(-6.0, 6.0)
    scale_x = rng.uniform(0.92, 1.08)
    scale_y = rng.uniform(0.94, 1.06)

    spots_svg: list[str] = []
    if variety in ("Tancho", "Tancho Goshiki"):
        # Iconic circular red spot on the head (near bottom y = +88)
        r = rng.uniform(16, 22)
        spots_svg.append(f'<ellipse cx="{rng.uniform(-2,2):.1f}" cy="88" rx="{r:.1f}" ry="{r*1.1:.1f}" fill="{spot_cols[0]}"/>')
        if variety == "Tancho Goshiki":
            for sy in range(-90, 60, 22):
                spots_svg.append(f'<ellipse cx="0" cy="{sy}" rx="{rng.uniform(22,34):.1f}" ry="10" fill="#475569" fill-opacity="0.45"/>')
    elif variety == "Shusui":
        spots_svg.append('<line x1="0" y1="-110" x2="0" y2="70" stroke="#1e293b" stroke-width="8" stroke-dasharray="9 6"/>')
        for side in (-1, 1):
            for sy in (-40, 15, 55):
                spots_svg.append(f'<ellipse cx="{side*30}" cy="{sy}" rx="14" ry="{rng.uniform(22,30):.1f}" fill="{spot_cols[0]}" fill-opacity="0.9"/>')
    elif variety in ("Yamabuki Ogon", "Platinum Ogon", "Ginrin Chagoi", "Karashigoi"):
        spots_svg.append(f'<ellipse cx="0" cy="0" rx="28" ry="110" fill="{spot_cols[0]}" fill-opacity="0.35"/>')
    else:
        num_spots = rng.randint(4, 9)
        for _ in range(num_spots):
            col = rng.choice(spot_cols)
            cx = rng.uniform(-34, 34)
            cy = rng.uniform(-105, 100)
            rx = rng.uniform(16, 36)
            ry = rng.uniform(18, 42)
            rot = rng.uniform(-35, 35)
            spots_svg.append(
                f'<ellipse cx="{cx:.1f}" cy="{cy:.1f}" rx="{rx:.1f}" ry="{ry:.1f}" '
                f'transform="rotate({rot:.1f} {cx:.1f} {cy:.1f})" fill="{col}" fill-opacity="0.92"/>'
            )

    ginrin_svg = ""
    if metallic:
        dots = []
        for gy in range(-95, 75, 16):
            for gx in range(-18, 22, 12):
                dots.append(f'<circle cx="{gx + rng.uniform(-2,2):.1f}" cy="{gy}" r="2.2" fill="#ffffff" fill-opacity="0.38"/>')
        ginrin_svg = "\n".join(dots)

    spots_block = "\n      ".join(spots_svg)

    return f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 420 560">
  <defs>
    <radialGradient id="tub{idx}" cx="48%" cy="46%" r="68%">
      <stop offset="0%" stop-color="#2268df"/>
      <stop offset="65%" stop-color="#1550b8"/>
      <stop offset="100%" stop-color="#0d3b8e"/>
    </radialGradient>
    <filter id="koiShadow{idx}" x="-25%" y="-25%" width="150%" height="150%">
      <feDropShadow dx="6" dy="10" stdDeviation="8" flood-color="#051c47" flood-opacity="0.52"/>
    </filter>
  </defs>
  <!-- Royal Blue Inspection Tub -->
  <rect width="420" height="560" fill="url(#tub{idx})"/>
  <!-- Molded tub floor rings -->
  <circle cx="210" cy="280" r="195" fill="none" stroke="#3b82f6" stroke-opacity="0.22" stroke-width="10"/>
  <circle cx="210" cy="280" r="135" fill="none" stroke="#0b3175" stroke-opacity="0.22" stroke-width="8"/>
  <circle cx="210" cy="280" r="132" fill="none" stroke="#60a5fa" stroke-opacity="0.16" stroke-width="3"/>
  <!-- Water surface shimmer -->
  <ellipse cx="145" cy="110" rx="95" ry="38" transform="rotate(-18 145 110)" fill="#ffffff" fill-opacity="0.06"/>

  <g filter="url(#koiShadow{idx})" transform="translate(210,285) rotate({tilt:.1f}) scale({scale_x:.2f},{scale_y:.2f})">
    <!-- Pectoral fins -->
    <ellipse cx="-50" cy="52" rx="34" ry="18" transform="rotate(28 -50 52)" fill="{fin_col}" fill-opacity="0.82"/>
    <ellipse cx="50" cy="52" rx="34" ry="18" transform="rotate(-28 50 52)" fill="{fin_col}" fill-opacity="0.82"/>
    <!-- Pelvic fins -->
    <ellipse cx="-32" cy="-18" rx="20" ry="11" transform="rotate(22 -32 -18)" fill="{fin_col}" fill-opacity="0.76"/>
    <ellipse cx="32" cy="-18" rx="20" ry="11" transform="rotate(-22 32 -18)" fill="{fin_col}" fill-opacity="0.76"/>
    <!-- Tail fin (at top) -->
    <path d="M 0,-118 Q -38,-178 -22,-204 Q 0,-176 22,-204 Q 38,-178 0,-118 Z" fill="{fin_col}" fill-opacity="0.82"/>
    <!-- Body (head facing down) -->
    <path d="M 0,138 C -42,134 -52,65 -42,0 C -32,-68 -14,-114 0,-130 C 14,-114 32,-68 42,0 C 52,65 42,134 0,138 Z" fill="{base_col}"/>
    <clipPath id="bodyClip{idx}">
      <path d="M 0,138 C -42,134 -52,65 -42,0 C -32,-68 -14,-114 0,-130 C 14,-114 32,-68 42,0 C 52,65 42,134 0,138 Z"/>
    </clipPath>
    <g clip-path="url(#bodyClip{idx})">
      {spots_block}
      {ginrin_svg}
    </g>
    <!-- Dorsal fin ridge -->
    <path d="M 0,-75 Q -4,-20 0,38" fill="none" stroke="#ffffff" stroke-opacity="0.28" stroke-width="5" stroke-linecap="round"/>
    <!-- Barbels -->
    <path d="M -12,134 Q -20,145 -26,144" fill="none" stroke="{base_col}" stroke-width="2.5" stroke-linecap="round"/>
    <path d="M 12,134 Q 20,145 26,144" fill="none" stroke="{base_col}" stroke-width="2.5" stroke-linecap="round"/>
    <!-- Eyes -->
    <circle cx="-22" cy="108" r="4.5" fill="#0f172a"/>
    <circle cx="22" cy="108" r="4.5" fill="#0f172a"/>
    <circle cx="-23" cy="109" r="1.5" fill="#ffffff"/>
    <circle cx="21" cy="109" r="1.5" fill="#ffffff"/>
  </g>
</svg>"""


def main() -> None:
    rng = random.Random(20261222)
    catalog_records = []

    for i in range(1, 101):
        variety, base_col, spot_cols, fin_col, metallic = VARIETIES[(i - 1) % len(VARIETIES)]
        breeder = BREEDERS[rng.randrange(len(BREEDERS))]
        batch = BATCHES[rng.randrange(len(BATCHES))]

        age_roll = rng.random()
        if age_roll < 0.38:
            age_class = "Tosai"
            length = rng.randint(21, 34)
            price = rng.choice(["6500", "7500", "8500", "9500", "11000", "12500", "14500"])
        elif age_roll < 0.78:
            age_class = "Nisai"
            length = rng.randint(35, 52)
            price = rng.choice(["16500", "19500", "24000", "28500", "32000", "38000", "Inquire"])
        else:
            age_class = rng.choice(["Sansai", "Yonsai+"])
            length = rng.randint(53, 74)
            price = rng.choice(["42000", "54000", "68000", "85000", "115000", "Inquire"])

        sex = "Unknown" if age_class == "Tosai" else rng.choice(["Female", "Female", "Male"])
        status_roll = rng.random()
        if status_roll < 0.80:
            status = "Available"
        elif status_roll < 0.90:
            status = "Reserved"
        elif status_roll < 0.96:
            status = "Sold"
        else:
            status = "Quarantine"

        koi_id = f"KRL-26-{i:03d}"
        filename = f"static/images/koi/tub/koi-{i:03d}.svg"
        svg = make_blue_tub_svg(i, rng, variety, base_col, spot_cols, fin_col, metallic)
        with open(filename, "w", encoding="utf-8") as f:
            f.write(svg)

        prev_len = max(16, length - rng.randint(4, 9))
        month = rng.randint(1, 12)
        day = rng.randint(1, 28)
        catalog_records.append(
            {
                "koi_id": koi_id,
                "title": f"{variety} {length}cm — {breeder.split()[0]}",
                "variety": variety,
                "breeder": breeder,
                "import_batch": batch,
                "age_class": age_class,
                "length_cm": length,
                "growth_log": f"{prev_len} cm (Oct 2026) -> {length} cm (Feb 2027)",
                "sex": sex,
                "price": price,
                "status": status,
                "photos": [f"/{filename}"],
                "video_url": "",
                "notes": f"Photographed in inspection tub. {variety} bred by {breeder}. Clean body conformation and healthy finnage.",
                "last_updated": f"2027-{month:02d}-{day:02d}",
            }
        )

    with open("app/koi_100.json", "w", encoding="utf-8") as f:
        json.dump(catalog_records, f, indent=2)

    print(f"GENERATED_{len(catalog_records)}_BLUE_TUB_KOI")


if __name__ == "__main__":
    main()
