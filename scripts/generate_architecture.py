"""
Generate an architecture diagram that reflects the actual Tockens setup:
- React SPA (Vite dev server) -> Django + DRF (runserver/gunicorn)
- WhiteNoise serves built static
- DB: SQLite by default, PostgreSQL optional (with stored procedures/views)
- Admin surfaces: Django admin; pgAdmin only when PostgreSQL is used.
Output: staticfiles/architecture.png
"""

from pathlib import Path
from PIL import Image, ImageDraw, ImageFont


ROOT = Path(__file__).resolve().parent.parent
OUT_PATH = ROOT / "staticfiles" / "architecture.png"
OUT_PATH.parent.mkdir(exist_ok=True)


def load_font(candidates, size):
    for path in candidates:
        try:
            return ImageFont.truetype(path, size)
        except Exception:
            continue
    return ImageFont.load_default()


TITLE_FONT = load_font(
    [
        "C:/Windows/Fonts/Georgia.ttf",
        "/usr/share/fonts/truetype/dejavu/DejaVuSerif.ttf",
    ],
    42,
)
BODY_FONT = load_font(
    [
        "C:/Windows/Fonts/arial.ttf",
        "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",
    ],
    22,
)
SMALL_FONT = load_font(
    [
        "C:/Windows/Fonts/arial.ttf",
        "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",
    ],
    18,
)

COLORS = {
    "bg": "#f5f7fb",
    "box": "#ffffff",
    "border": "#9aa3b5",
    "text": "#1b1f29",
    "muted": "#4a5668",
    "label": "#c9ced8",
    "arrow": "#111111",
    "accent": "#7f75e6",
}


def draw_box(draw, box, text):
    draw.rectangle(box, outline=COLORS["border"], width=3, fill=COLORS["box"])
    x0, y0, x1, y1 = box
    w = x1 - x0
    h = y1 - y0
    lines = text.split("\n")
    total_h = 0
    line_sizes = []
    for line in lines:
        _, _, lw, lh = draw.textbbox((0, 0), line, font=BODY_FONT)
        line_sizes.append((lw, lh))
        total_h += lh
    total_h += (len(lines) - 1) * 6
    cur_y = y0 + (h - total_h) // 2
    for (line, (lw, lh)) in zip(lines, line_sizes):
        cur_x = x0 + (w - lw) // 2
        draw.text((cur_x, cur_y), line, font=BODY_FONT, fill=COLORS["text"])
        cur_y += lh + 6


def draw_arrow(draw, start, end, dash=False, label=None, color=None):
    if dash:
        # dashed line
        dash_len = 8
        gap = 6
        dx = end[0] - start[0]
        dy = end[1] - start[1]
        dist = (dx**2 + dy**2) ** 0.5
        steps = int(dist // (dash_len + gap))
        for i in range(steps + 1):
            t0 = i * (dash_len + gap) / dist if dist else 0
            t1 = min(t0 + dash_len / dist, 1)
            x0 = start[0] + dx * t0
            y0 = start[1] + dy * t0
            x1 = start[0] + dx * t1
            y1 = start[1] + dy * t1
            draw.line([(x0, y0), (x1, y1)], fill=color or COLORS["arrow"], width=3)
    else:
        draw.line([start, end], fill=color or COLORS["arrow"], width=3)

    # arrow head
    head_len = 12
    head_width = 8
    dx = end[0] - start[0]
    dy = end[1] - start[1]
    dist = max((dx**2 + dy**2) ** 0.5, 0.001)
    ux, uy = dx / dist, dy / dist
    left = (end[0] - ux * head_len - uy * head_width, end[1] - uy * head_len + ux * head_width)
    right = (end[0] - ux * head_len + uy * head_width, end[1] - uy * head_len - ux * head_width)
    draw.polygon([end, left, right], fill=color or COLORS["arrow"])

    if label:
        # place label at mid
        mid = ((start[0] + end[0]) / 2, (start[1] + end[1]) / 2)
        draw_label(draw, mid, label)


def draw_label(draw, center, text):
    pad_x, pad_y = 8, 4
    _, _, tw, th = draw.textbbox((0, 0), text, font=SMALL_FONT)
    box = (
        center[0] - tw / 2 - pad_x,
        center[1] - th / 2 - pad_y,
        center[0] + tw / 2 + pad_x,
        center[1] + th / 2 + pad_y,
    )
    draw.rectangle(box, fill=COLORS["label"], outline=COLORS["border"])
    draw.text((box[0] + pad_x, box[1] + pad_y), text, font=SMALL_FONT, fill=COLORS["text"])


def main():
    img = Image.new("RGB", (1400, 900), COLORS["bg"])
    d = ImageDraw.Draw(img)

    title = "Архитектура Tockens (факт: Django + React SPA + SQLite/PostgreSQL)"
    d.text((30, 20), title, font=TITLE_FONT, fill=COLORS["text"])

    # Define boxes (x0, y0, x1, y1)
    client_box = (80, 120, 420, 210)
    vite_box = (80, 230, 420, 300)
    backend_box = (520, 170, 940, 280)
    static_box = (520, 320, 940, 400)
    admin_box = (1020, 170, 1320, 240)
    db_sqlite_box = (520, 520, 800, 610)
    db_pg_box = (880, 520, 1200, 610)
    sp_box = (880, 640, 1200, 730)
    pgadmin_box = (1020, 400, 1320, 470)

    draw_box(d, client_box, "Клиентское приложение\nReact SPA (build)")
    draw_box(d, vite_box, "Vite dev server\n:5173 (локальная разработка)")
    draw_box(d, backend_box, "Django + DRF\nrunserver :8000 (dev)\nGunicorn (prod)\nJWT + Session auth\nCORS/REST JSON")
    draw_box(d, static_box, "WhiteNoise /static\nСтатика: React build + brandbook\nCompressedManifest")
    draw_box(d, admin_box, "Django Admin\n/ admin")
    draw_box(d, db_sqlite_box, "SQLite (по умолчанию)\nфайл db.sqlite3")
    draw_box(d, db_pg_box, "PostgreSQL (если заданы env)\nDATABASE_HOST/USER/NAME/PASSWORD")
    draw_box(d, sp_box, "Хранимые процедуры/VIEW (PostgreSQL)\nsp_issue_tokens\nsp_label_sell_tokens\nsp_run_dividend_schedule\n+ аналитические VIEW")
    draw_box(d, pgadmin_box, "pgAdmin (опционально)\nport 5050")

    # Arrows and labels
    # SPA build served by Django/WhiteNoise
    draw_arrow(d, (client_box[2], (client_box[1] + client_box[3]) / 2), (backend_box[0], backend_box[1] + 10), label="HTTP :8000")
    draw_arrow(d, (vite_box[2], (vite_box[1] + vite_box[3]) / 2), (client_box[0], (client_box[1] + client_box[3]) / 2), label="Dev proxy :5173", dash=True)
    draw_arrow(d, ((backend_box[0] + backend_box[2]) / 2, backend_box[3]), ((static_box[0] + static_box[2]) / 2, static_box[1]), dash=True, label="WhiteNoise")
    draw_arrow(d, ((backend_box[0] + backend_box[2]) / 2, backend_box[3]), ((db_sqlite_box[0] + db_sqlite_box[2]) / 2, db_sqlite_box[1]), label="ORM")
    draw_arrow(d, ((backend_box[0] + backend_box[2]) / 2 + 120, backend_box[3]), ((db_pg_box[0] + db_pg_box[2]) / 2, db_pg_box[1]), label="TCP 5432")
    draw_arrow(d, ((db_pg_box[0] + db_pg_box[2]) / 2, db_pg_box[3]), ((sp_box[0] + sp_box[2]) / 2, sp_box[1]), label="CALL proc")
    draw_arrow(d, ((pgadmin_box[0] + pgadmin_box[2]) / 2, pgadmin_box[3]), ((db_pg_box[0] + db_pg_box[2]) / 2, db_pg_box[1]), label="TCP 5432")
    draw_arrow(d, ((backend_box[2]), backend_box[2] - 260), (admin_box[0], (admin_box[1] + admin_box[3]) / 2), dash=True, label="STAFF auth")

    img.save(OUT_PATH)
    print(f"Created {OUT_PATH.relative_to(ROOT)}")

    img.save(OUT_PATH)
    print(f"Created {OUT_PATH.relative_to(ROOT)}")


if __name__ == "__main__":
    main()
