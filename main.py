import os
import squarify

from github import fetch_github_languages

GITHUB_USERNAME = "coolbrew"
GITHUB_TOKEN = os.environ.get("GH_TOKEN")

def generate_treemap_svg(languages, width=800, height=320, gap=6, radius=10, output_path="lang.svg", others_threshold=0.01):
    if not 0 <= others_threshold <= 1:
        raise ValueError("others_threshold must be within [0, 1]")

    if not languages:
        print("no languages data found")
        return

    sorted_langs = sorted(languages, key=lambda x: x["value"], reverse=True)
    total_value = sum(item["value"] for item in sorted_langs)
    if total_value <= 0:
        print("no known languages")
        return

    others_value = 0
    retained = []
    for lang in sorted_langs:
        if lang["name"] in {"Others", "Misc"} or lang["value"] / total_value < others_threshold:
            others_value += lang["value"]
        else:
            retained.append(lang)
    sorted_langs = retained

    if others_value:
        sorted_langs.append({
            "name": "Others",
            "value": others_value,
            "color": "#6e7681",
            "icon_path": None,
        })
        sorted_langs.sort(key=lambda item: item["value"], reverse=True)

    values = [item["value"] for item in sorted_langs]

    normed = squarify.normalize_sizes(values, width, height)
    rects = squarify.squarify(normed, 0, 0, width, height)

    svg_blocks = []
    for idx, (lang, rect) in enumerate(zip(sorted_langs, rects)):
        x = rect["x"] + gap / 2
        y = rect["y"] + gap / 2
        w = max(0, rect["dx"] - gap)
        h = max(0, rect["dy"] - gap)

        if w <= 0 or h <= 0:
            continue

        pct = (lang["value"] / total_value) * 100
        min_side = min(w, h)
        icon_target_size = max(18, min(min_side * 0.48, 76))
        scale = icon_target_size / 24.0

        center_x = x + w / 2
        center_y = y + h / 2
        icon_tx = center_x - (icon_target_size / 2)
        icon_ty = center_y - (icon_target_size / 2)
        delay = idx * 0.08
        icon_svg = ""
        if lang.get("icon_path"):
            icon_svg = f"""
            <g transform="translate({icon_tx:.2f}, {icon_ty:.2f}) scale({scale:.4f})">
                <path d="{lang['icon_path']}" fill="#ffffff" />
            </g>"""

        block = f"""
        <g class="tile" style="animation-delay: {delay:.2f}s; transform-origin: {center_x:.1f}px {center_y:.1f}px;">
            <title>{lang['name']}: {pct:.1f}%</title>
            <rect x="{x:.2f}" y="{y:.2f}" width="{w:.2f}" height="{h:.2f}" rx="{radius}" fill="{lang['color']}" />
            <rect x="{x + 0.5:.2f}" y="{y + 0.5:.2f}" width="{max(0, w - 1):.2f}" height="{max(0, h - 1):.2f}" rx="{radius}" fill="none" stroke="rgba(255,255,255,0.18)" stroke-width="1" />
            {icon_svg}
        </g>"""
        svg_blocks.append(block)

    svg_content = f"""<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="{height}" viewBox="0 0 {width} {height}">
    <style>
        svg {{ background-color: transparent; }}
        .tile {{ opacity: 0; animation: popIn 0.55s cubic-bezier(0.16, 1, 0.3, 1) forwards; }}
        @keyframes popIn {{
            0% {{ opacity: 0; transform: scale(0.92); }}
            100% {{ opacity: 1; transform: scale(1); }}
        }}
    </style>
        {''.join(svg_blocks)}
    </svg>"""

    with open(output_path, "w", encoding="utf-8") as f:
        f.write(svg_content)

if __name__ == "__main__":
    langs = fetch_github_languages(GITHUB_USERNAME, GITHUB_TOKEN)
    generate_treemap_svg(langs)
