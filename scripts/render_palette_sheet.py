"""Render the role palette JSON as matching SVG and PNG swatch sheets.

Maintenance helper; requires existing Pillow and an explicitly selected font.
The JSON is the palette source. No scientific figure or drawing is edited.
"""

import argparse
import json
import math
from pathlib import Path
import re
import xml.etree.ElementTree as ET

from PIL import Image, ImageDraw, ImageFont


def luminance(value):
    rgb = [int(value[i:i + 2], 16) / 255 for i in (1, 3, 5)]
    linear = [v / 12.92 if v <= 0.04045 else ((v + 0.055) / 1.055) ** 2.4 for v in rgb]
    return sum(a * b for a, b in zip(linear, (0.2126, 0.7152, 0.0722)))


def contrast(a, b):
    low, high = sorted((luminance(a), luminance(b)))
    return (high + 0.05) / (low + 0.05)


def validate(data):
    """Screen the actual text/edge pairings supplied by the library."""
    ids = set()
    for palette in data["palettes"]:
        if palette["id"] in ids:
            raise ValueError("Duplicate palette ID")
        ids.add(palette["id"])
        color_ids = set()
        for color in palette["colors"]:
            if color["id"] in color_ids:
                raise ValueError("Duplicate colour ID")
            color_ids.add(color["id"])
            for key in ("fill", "stroke", "accent", "on_accent"):
                if not re.fullmatch(r"#[0-9A-Fa-f]{6}", color[key]):
                    raise ValueError(f"Invalid {key} for {palette['id']}/{color['id']}")
            pairs = [
                (data["text"], color["fill"], 4.5),
                (color["stroke"], color["fill"], 3.0),
                (color["stroke"], data["canvas"], 3.0),
                (color["on_accent"], color["accent"], 4.5),
            ]
            for a, b, minimum in pairs:
                if contrast(a, b) < minimum:
                    raise ValueError(f"Low contrast pairing in {palette['id']}/{color['id']}")


class Sheet:
    scale = 2

    def __init__(self, width, height, font, bold_font):
        self.width, self.height = width, height
        self.image = Image.new("RGB", (width * self.scale, height * self.scale), "white")
        self.draw = ImageDraw.Draw(self.image)
        self.font_path = font
        self.bold_path = bold_font or font
        self.fonts = {}
        self.svg = ET.Element("svg", {
            "xmlns": "http://www.w3.org/2000/svg", "width": str(width),
            "height": str(height), "viewBox": f"0 0 {width} {height}",
        })

    def box(self, x, y, w, h, fill, stroke=None, weight=1, radius=0):
        attrs = {"x": str(x), "y": str(y), "width": str(w), "height": str(h), "fill": fill}
        if stroke:
            attrs.update({"stroke": stroke, "stroke-width": str(weight)})
        if radius:
            attrs["rx"] = str(radius)
        ET.SubElement(self.svg, "rect", attrs)
        s = self.scale
        self.draw.rounded_rectangle(
            (x * s, y * s, (x + w) * s, (y + h) * s), radius=radius * s,
            fill=fill, outline=stroke, width=max(1, round(weight * s)),
        )

    def line(self, x1, y1, x2, y2, color, weight=1):
        ET.SubElement(self.svg, "line", {"x1": str(x1), "y1": str(y1), "x2": str(x2),
                                           "y2": str(y2), "stroke": color, "stroke-width": str(weight)})
        s = self.scale
        self.draw.line((x1 * s, y1 * s, x2 * s, y2 * s), fill=color, width=round(weight * s))

    def triangle(self, points, color):
        ET.SubElement(self.svg, "polygon", {"points": " ".join(f"{x},{y}" for x, y in points), "fill": color})
        self.draw.polygon([(x * self.scale, y * self.scale) for x, y in points], fill=color)

    def text(self, x, baseline, value, size=18, color="#161616", bold=False, align="left"):
        key = size, bold
        if key not in self.fonts:
            self.fonts[key] = ImageFont.truetype(str(self.bold_path if bold else self.font_path), size * self.scale)
        font = self.fonts[key]
        width = self.draw.textlength(value, font=font) / self.scale
        if align == "center":
            x -= width / 2
        elif align == "right":
            x -= width
        ET.SubElement(self.svg, "text", {
            "x": str(x), "y": str(baseline), "font-family": "Arial, Microsoft YaHei, sans-serif",
            "font-size": str(size), "font-weight": "700" if bold else "400", "fill": color,
        }).text = value
        self.draw.text((x * self.scale, baseline * self.scale), value, font=font, fill=color, anchor="ls")

    def card(self, x, y, width, color):
        """Three swatches follow the single sheet-level role legend."""
        swatch_gap = 8
        swatch_width = (width - swatch_gap * 2) / 3
        for i, field in enumerate(("fill", "stroke", "accent")):
            left = x + i * (swatch_width + swatch_gap)
            self.box(left, y, swatch_width, 34, color[field], "#DDE1E6", radius=4)
            self.text(left + swatch_width / 2, y + 56, color[field], 13, "#525252", align="center")

    def save(self, svg, png):
        ET.indent(self.svg, space="  ")
        ET.ElementTree(self.svg).write(svg, encoding="utf-8", xml_declaration=True)
        self.image.resize((self.width, self.height), Image.Resampling.LANCZOS).save(png)


def render(data, font, bold_font, svg, png):
    validate(data)
    width, margin, gap, columns = 1440, 32, 24, 4
    card_width = (width - margin * 2 - gap * (columns - 1)) // columns
    group_heights = [34 + math.ceil(len(p["colors"]) / columns) * 76 + 18 for p in data["palettes"]]
    height = 84 + sum(group_heights) + 128
    sheet = Sheet(width, height, font, bold_font)
    sheet.text(margin, 47, "p02 色板", 30, bold=True)
    sheet.text(width - margin, 44, "每组三格：填充 / 描边 / 强调", 18, "#525252", align="right")
    y = 84
    for palette, group_height in zip(data["palettes"], group_heights):
        sheet.text(margin, y + 22, palette["label"], 22, bold=True)
        for i, color in enumerate(palette["colors"]):
            sheet.card(margin + (i % columns) * (card_width + gap), y + 34 + (i // columns) * 76,
                       card_width, color)
        y += group_height
    neutral = data["neutral"]
    sheet.line(margin, y, width - margin, y, "#DDE1E6")
    sheet.text(margin, y + 32, "共享中性", 22, bold=True)
    sheet.card(margin, y + 46, card_width, neutral)
    sheet.save(svg, png)
    return width, height


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for flag in ("input", "svg", "png", "font"):
        parser.add_argument("--" + flag, type=Path, required=True)
    parser.add_argument("--bold-font", type=Path)
    args = parser.parse_args()
    data = json.loads(args.input.read_text(encoding="utf-8"))
    size = render(data, args.font, args.bold_font, args.svg, args.png)
    print(f"Rendered {len(data['palettes'])} palette groups at {size[0]} x {size[1]}.")


if __name__ == "__main__":
    main()
