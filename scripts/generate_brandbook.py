"""
Generate light and dark one-page brandbook images for the Tockens project.
Uses Pillow only; no external assets or internet required.
"""

from pathlib import Path
from PIL import Image, ImageDraw, ImageFont, ImageColor


ROOT = Path(__file__).resolve().parent.parent
OUT_DIR = ROOT / "staticfiles"
OUT_DIR.mkdir(exist_ok=True)


def load_font(candidates, size):
    """Try a list of font paths/names; fall back to default."""
    for path in candidates:
        try:
            return ImageFont.truetype(path, size)
        except Exception:
            continue
    return ImageFont.load_default()


SERIF_FONT = load_font(
    [
        "C:/Windows/Fonts/Georgia.ttf",
        "/usr/share/fonts/truetype/dejavu/DejaVuSerif.ttf",
    ],
    48,
)
SANS_FONT = load_font(
    [
        "C:/Windows/Fonts/arial.ttf",
        "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",
    ],
    26,
)
SMALL_FONT = load_font(
    [
        "C:/Windows/Fonts/arial.ttf",
        "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",
    ],
    20,
)
MONO_FONT = load_font(
    [
        "/usr/share/fonts/truetype/dejavu/DejaVuSansMono.ttf",
        "C:/Windows/Fonts/consola.ttf",
    ],
    20,
)


THEMES = {
    # Светлая версия на основе интерфейса: голубые и фиолетовые CTA, холодные тёмные тексты.
    "light": {
        "bg": "#f4f7fb",
        "text": "#0f192d",
        "muted": "#5c6b80",
        "primary": "#0f192d",
        "accent": "#7f75e6",   # фиолетовый CTA
        "accent_alt": "#5cb7ff",  # голубой CTA
        "danger": "#f2777f",
        "secondary": "#1f2c3d",
        "surface": "#ffffff",
        "swatches": [
            ("Deep Navy", "#0f192d"),
            ("Card Navy", "#0f1d2c"),
            ("Accent Purple", "#7f75e6"),
            ("Accent Blue", "#5cb7ff"),
            ("Coral", "#f2777f"),
            ("Mint Success", "#00a777"),
            ("Muted Gray", "#5c6b80"),
        ],
    },
    # Тёмная версия близкая к дашборду: глубокие синие карточки + акценты.
    "dark": {
        "bg": "#0d1322",
        "text": "#f4f7fb",
        "muted": "#9cb1c8",
        "primary": "#f4f7fb",
        "accent": "#7f75e6",     # фиолетовая кнопка
        "accent_alt": "#5cb7ff", # голубая кнопка
        "danger": "#f2777f",
        "secondary": "#1c2b3f",
        "surface": "#101c2b",
        "swatches": [
            ("Background", "#0d1322"),
            ("Card Navy", "#101c2b"),
            ("Accent Purple", "#7f75e6"),
            ("Accent Blue", "#5cb7ff"),
            ("Coral", "#f2777f"),
            ("Mint Success", "#00a777"),
            ("Muted Gray", "#9cb1c8"),
        ],
    },
}


def draw_heading(draw, text, pos, font, color):
    draw.text(pos, text, font=font, fill=color)
    _, _, _, h = draw.textbbox(pos, text, font=font)
    return h + 16


def draw_palette(draw, start_x, y, swatches, text_color, label_font, mono_font):
    box_w, box_h = 180, 70
    gap = 24
    x = start_x
    for name, color in swatches:
        draw.rectangle([x, y, x + box_w, y + box_h], fill=color, outline=text_color)
        label = f"{name}"
        draw.text((x + 10, y + box_h + 6), label, font=label_font, fill=text_color)
        rgb = ImageColor.getrgb(color)
        hex_text = f"{color.upper()}  RGB {rgb[0]},{rgb[1]},{rgb[2]}"
        draw.text((x + 10, y + box_h + 28), hex_text, font=mono_font, fill=text_color)
        x += box_w + gap
    return y + box_h + 60


def draw_buttons(draw, x, y, theme):
    primary_rect = [x, y, x + 180, y + 46]
    draw.rounded_rectangle(primary_rect, radius=12, fill=theme["accent"])
    draw.text((x + 20, y + 10), "Primary", font=SMALL_FONT, fill=theme["surface"])

    x2 = x + 220
    secondary_rect = [x2, y, x2 + 180, y + 46]
    draw.rounded_rectangle(secondary_rect, radius=12, fill=theme.get("accent_alt", theme["accent"]))
    draw.text((x2 + 20, y + 10), "Secondary", font=SMALL_FONT, fill=theme["surface"])

    x3 = x2 + 220
    disabled_rect = [x3, y, x3 + 180, y + 46]
    draw.rounded_rectangle(disabled_rect, radius=12, fill="#445066")
    draw.text((x3 + 18, y + 10), "Disabled", font=SMALL_FONT, fill="#e6e8ec")

    x4 = x3 + 220
    input_rect = [x4, y, x4 + 220, y + 46]
    draw.rounded_rectangle(input_rect, radius=12, outline=theme["secondary"], fill=theme["surface"], width=2)
    draw.text((x4 + 16, y + 10), "support@example.com", font=SMALL_FONT, fill=theme["muted"])
    return y + 70


def draw_grid(draw, start_x, y, width, text_color):
    cols = 12
    gutter = 12
    bar_w = 6
    total_gutter = gutter * (cols + 1)
    bar_area = width - total_gutter
    bar_width = bar_area / cols
    x = start_x + gutter
    max_h = 90
    for _ in range(cols):
        draw.rectangle([x, y, x + bar_width, y + max_h], fill=None, outline=text_color, width=2)
        x += bar_width + gutter
    return y + max_h + 16


def draw_visual_tone(draw, x, y, theme):
    tone_colors = [
        theme["accent"],
        theme["secondary"],
        "#c3b6a4",
        "#f5efe6" if theme["bg"] != "#0c121a" else "#2b333f",
    ]
    box_w, box_h = 140, 70
    gap = 16
    for i, color in enumerate(tone_colors):
        draw.rectangle([x + i * (box_w + gap), y, x + i * (box_w + gap) + box_w, y + box_h], fill=color, outline=theme["text"])
    return y + box_h + 24


def render(theme_name, theme):
    img = Image.new("RGB", (1400, 2000), color=theme["bg"])
    draw = ImageDraw.Draw(img)

    x0, y = 70, 60
    y = draw_heading(draw, f"Tockens — One-Page Brandbook ({theme_name})", (x0, y), SANS_FONT, theme["text"])

    # 1. Logo
    y = draw_heading(draw, "1. Логотип (вордмарк)", (x0, y), SMALL_FONT, theme["text"])
    logo_font = load_font(
        [
            "C:/Windows/Fonts/Georgia.ttf",
            "/usr/share/fonts/truetype/dejavu/DejaVuSerif.ttf",
        ],
        64,
    )
    draw.text((x0, y), "Tockens", font=logo_font, fill=theme["accent"])
    y += 84

    # 2. Palette
    y = draw_heading(draw, "2. Палитра", (x0, y), SMALL_FONT, theme["text"])
    y = draw_palette(draw, x0, y, theme["swatches"], theme["text"], SMALL_FONT, MONO_FONT)

    # 3. Typography
    y = draw_heading(draw, "3. Типографика", (x0, y), SMALL_FONT, theme["text"])
    draw.text((x0, y), "H1 — Playfair/Georgia Bold", font=SERIF_FONT, fill=theme["text"])
    y += 56
    draw.text((x0, y), "H2 — Arial/Inter Semibold", font=SANS_FONT, fill=theme["text"])
    y += 40
    draw.text((x0, y), "Body — Inter/Arial Regular · line-height 1.5 · цифры Tabular", font=SMALL_FONT, fill=theme["muted"])
    y += 40

    # 4. UI Elements
    y = draw_heading(draw, "4. UI-элементы", (x0, y), SMALL_FONT, theme["text"])
    y = draw_buttons(draw, x0, y, theme)

    # 5. Grid
    y = draw_heading(draw, "5. Сетка и отступы", (x0, y), SMALL_FONT, theme["text"])
    y = draw_grid(draw, x0, y, width=1200, text_color=theme["secondary"])

    # 6. Visual tone
    y = draw_heading(draw, "6. Визуальный стиль и тон", (x0, y), SMALL_FONT, theme["text"])
    y = draw_visual_tone(draw, x0, y, theme)
    draw.text(
        (x0, y),
        "Тон: уверенный и прозрачный. Избегаем кислотных оттенков, сохраняем чистые плоскости.",
        font=SMALL_FONT,
        fill=theme["text"],
    )

    out_path = OUT_DIR / f"brandbook_{theme_name}.png"
    img.save(out_path)
    return out_path


def main():
    outputs = []
    for name, theme in THEMES.items():
        outputs.append(render(name, theme))
    print("Created:", ", ".join(str(p.relative_to(ROOT)) for p in outputs))


if __name__ == "__main__":
    main()
