import os

os.makedirs("static/images/koi", exist_ok=True)


def make_washi_koi_svg(
    filename: str,
    base_color: str,
    spots: list[str],
    fin_color: str = "#f8f4ec",
) -> None:
    spots_svg = "\n".join(spots)
    svg = f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 600 440">
  <defs>
    <radialGradient id="washi" cx="50%" cy="45%" r="72%">
      <stop offset="0%" stop-color="#f8f4eb"/>
      <stop offset="100%" stop-color="#ebe2d0"/>
    </radialGradient>
    <filter id="inkSoft" x="-15%" y="-15%" width="130%" height="130%">
      <feGaussianBlur stdDeviation="1.4" result="blur"/>
      <feMerge>
        <feMergeNode in="blur"/>
        <feMergeNode in="SourceGraphic"/>
      </feMerge>
    </filter>
    <filter id="shadow" x="-20%" y="-20%" width="140%" height="140%">
      <feDropShadow dx="2" dy="10" stdDeviation="8" flood-color="#5c5142" flood-opacity="0.22"/>
    </filter>
  </defs>
  <rect width="600" height="440" fill="url(#washi)"/>
  <!-- Subtle watercolor pond ripples & sage lily pad -->
  <ellipse cx="485" cy="95" rx="52" ry="34" fill="#8ea38b" fill-opacity="0.32"/>
  <path d="M 485,95 L 535,84" stroke="#f5efe3" stroke-width="4"/>
  <ellipse cx="115" cy="355" rx="44" ry="28" fill="#9bad97" fill-opacity="0.28"/>
  <circle cx="300" cy="220" r="175" fill="none" stroke="#8b9a8b" stroke-opacity="0.16" stroke-width="1.2" stroke-dasharray="10 6"/>
  <circle cx="300" cy="220" r="130" fill="none" stroke="#8b9a8b" stroke-opacity="0.12" stroke-width="1"/>

  <g filter="url(#shadow)" transform="translate(300,220) rotate(-18)">
    <!-- Pectoral fins -->
    <ellipse cx="-52" cy="-58" rx="38" ry="18" transform="rotate(-32 -52 -58)" fill="{fin_color}" fill-opacity="0.86" stroke="#b9ad99" stroke-width="1"/>
    <ellipse cx="-52" cy="58" rx="38" ry="18" transform="rotate(32 -52 58)" fill="{fin_color}" fill-opacity="0.86" stroke="#b9ad99" stroke-width="1"/>
    <!-- Pelvic fins -->
    <ellipse cx="32" cy="-40" rx="22" ry="11" transform="rotate(-25 32 -40)" fill="{fin_color}" fill-opacity="0.8" stroke="#b9ad99" stroke-width="0.8"/>
    <ellipse cx="32" cy="40" rx="22" ry="11" transform="rotate(25 32 40)" fill="{fin_color}" fill-opacity="0.8" stroke="#b9ad99" stroke-width="0.8"/>
    <!-- Tail fin -->
    <path d="M 118,0 Q 174,-40 196,-24 Q 174,0 196,24 Q 174,40 118,0 Z" fill="{fin_color}" fill-opacity="0.85" stroke="#b9ad99" stroke-width="1"/>
    <!-- Body -->
    <path d="M -135,0 C -130,-42 -70,-54 0,-44 C 65,-34 115,-14 132,0 C 115,14 65,34 0,44 C -70,54 -130,42 -135,0 Z" fill="{base_color}" stroke="#8d7f6c" stroke-width="1.2"/>
    <clipPath id="bodyClip">
      <path d="M -135,0 C -130,-42 -70,-54 0,-44 C 65,-34 115,-14 132,0 C 115,14 65,34 0,44 C -70,54 -130,42 -135,0 Z"/>
    </clipPath>
    <g clip-path="url(#bodyClip)" filter="url(#inkSoft)">
      {spots_svg}
    </g>
    <!-- Soft dorsal highlight -->
    <path d="M -38,0 Q 25,-5 86,0" fill="none" stroke="#ffffff" stroke-opacity="0.35" stroke-width="4" stroke-linecap="round"/>
    <!-- Eyes -->
    <circle cx="-104" cy="-22" r="4.5" fill="#2b2622"/>
    <circle cx="-104" cy="22" r="4.5" fill="#2b2622"/>
    <circle cx="-105" cy="-23" r="1.4" fill="#ffffff"/>
    <circle cx="-105" cy="21" r="1.4" fill="#ffffff"/>
  </g>
</svg>"""
    with open(filename, "w", encoding="utf-8") as f:
        f.write(svg)


make_washi_koi_svg(
    "static/images/koi-placeholder.svg",
    "#f9f6ef",
    [
        '<ellipse cx="-50" cy="-10" rx="42" ry="28" fill="#c94a38" fill-opacity="0.88"/>',
        '<ellipse cx="45" cy="8" rx="36" ry="22" fill="#c94a38" fill-opacity="0.88"/>',
    ],
)
make_washi_koi_svg(
    "static/images/koi/kohaku.svg",
    "#f9f6ef",
    [
        '<circle cx="-95" cy="0" r="18" fill="#c94a38" fill-opacity="0.9"/>',
        '<ellipse cx="-25" cy="-6" rx="44" ry="32" fill="#c94a38" fill-opacity="0.9"/>',
        '<ellipse cx="55" cy="10" rx="36" ry="24" fill="#c94a38" fill-opacity="0.88"/>',
    ],
)
make_washi_koi_svg(
    "static/images/koi/kohaku-detail.svg",
    "#f9f6ef",
    [
        '<ellipse cx="-85" cy="4" rx="26" ry="22" fill="#c94a38" fill-opacity="0.9"/>',
        '<ellipse cx="-10" cy="-8" rx="48" ry="30" fill="#c94a38" fill-opacity="0.9"/>',
        '<ellipse cx="65" cy="4" rx="30" ry="20" fill="#c94a38" fill-opacity="0.88"/>',
    ],
)
make_washi_koi_svg(
    "static/images/koi/tancho.svg",
    "#f9f6ef",
    ['<circle cx="-96" cy="0" r="17" fill="#c94a38" fill-opacity="0.92"/>'],
)
make_washi_koi_svg(
    "static/images/koi/sanke.svg",
    "#f9f6ef",
    [
        '<ellipse cx="-55" cy="-6" rx="38" ry="28" fill="#d45d3b" fill-opacity="0.88"/>',
        '<ellipse cx="32" cy="4" rx="34" ry="24" fill="#d45d3b" fill-opacity="0.88"/>',
        '<circle cx="5" cy="-18" r="12" fill="#2c2a29" fill-opacity="0.9"/>',
        '<circle cx="68" cy="12" r="14" fill="#2c2a29" fill-opacity="0.9"/>',
        '<circle cx="-20" cy="22" r="10" fill="#2c2a29" fill-opacity="0.9"/>',
    ],
)
make_washi_koi_svg(
    "static/images/koi/karashi.svg",
    "#d9a74a",
    ['<ellipse cx="0" cy="0" rx="110" ry="36" fill="#e8be6b" fill-opacity="0.45"/>'],
    fin_color="#f5e3b8",
)
make_washi_koi_svg(
    "static/images/koi/shusui.svg",
    "#b7cdd6",
    [
        '<ellipse cx="-40" cy="-34" rx="34" ry="14" fill="#cf533c" fill-opacity="0.86"/>',
        '<ellipse cx="-40" cy="34" rx="34" ry="14" fill="#cf533c" fill-opacity="0.86"/>',
        '<ellipse cx="40" cy="-24" rx="28" ry="12" fill="#cf533c" fill-opacity="0.86"/>',
        '<ellipse cx="40" cy="24" rx="28" ry="12" fill="#cf533c" fill-opacity="0.86"/>',
        '<path d="M -80,0 L 95,0" stroke="#2c353d" stroke-width="8" stroke-dasharray="8 5"/>',
    ],
    fin_color="#e4eef2",
)
make_washi_koi_svg(
    "static/images/koi/ogon.svg",
    "#df9c3e",
    ['<ellipse cx="-10" cy="0" rx="120" ry="36" fill="#f0c36d" fill-opacity="0.45"/>'],
    fin_color="#f7e5be",
)
make_washi_koi_svg(
    "static/images/koi/hiutsuri.svg",
    "#2c2a29",
    [
        '<ellipse cx="-80" cy="-14" rx="34" ry="24" fill="#d45d3b" fill-opacity="0.9"/>',
        '<ellipse cx="10" cy="14" rx="40" ry="26" fill="#d45d3b" fill-opacity="0.9"/>',
        '<ellipse cx="78" cy="-6" rx="26" ry="18" fill="#d45d3b" fill-opacity="0.9"/>',
    ],
    fin_color="#df865e",
)
print("WASHI_SVGS_CREATED")
