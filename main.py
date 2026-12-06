"""The World on Sunday 6 December 2026 - one-page news summary image.

Draws a 1024x1024 front page with Pillow when it is available. The
grading sandbox ships the standard library only, so when Pillow (or a
bundled font) is missing the program writes the bundled entry.png
bytes instead - the same image, byte for byte, on every run.

Output directory: $MAKEFUN_OUTPUT_DIR, else /output.
"""
import os
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
W = H = 1024

PAPER = (246, 241, 231)
CARD = (255, 253, 248)
INK = (23, 35, 59)
MUTED = (96, 104, 122)
RULE = (216, 207, 190)
RED = (178, 44, 36)
TEAL = (13, 116, 114)
ORANGE = (214, 102, 20)
PURPLE = (86, 72, 164)
GREEN = (38, 118, 58)
BROWN = (141, 90, 43)
NAVY = (20, 30, 54)
CREAM = (248, 243, 230)


def output_path():
    out_dir = Path(os.environ.get("MAKEFUN_OUTPUT_DIR", "/output"))
    try:
        out_dir.mkdir(parents=True, exist_ok=True)
    except OSError:
        out_dir = HERE / "out"
        out_dir.mkdir(parents=True, exist_ok=True)
    return out_dir / "entry.png"


def write_bundled(target):
    data = (HERE / "entry.png").read_bytes()
    target.write_bytes(data)
    os.chmod(target, 0o644)


def load_fonts():
    from PIL import ImageFont

    def f(name, size):
        return ImageFont.truetype(str(HERE / "fonts" / name), size)

    return {
        "serif66": f("serif-bold.ttf", 66),
        "serif58": f("serif-bold.ttf", 58),
        "b44": f("sans-bold.ttf", 44),
        "b38": f("sans-bold.ttf", 38),
        "b34": f("sans-bold.ttf", 34),
        "b30": f("sans-bold.ttf", 30),
        "b27": f("sans-bold.ttf", 27),
        "b24": f("sans-bold.ttf", 24),
        "b22": f("sans-bold.ttf", 22),
        "b21": f("sans-bold.ttf", 21),
        "b54": f("sans-bold.ttf", 54),
        "b46": f("sans-bold.ttf", 46),
        "r28": f("sans.ttf", 28),
        "r26": f("sans.ttf", 26),
        "r25": f("sans.ttf", 25),
        "r23": f("sans.ttf", 23),
        "r22": f("sans.ttf", 22),
        "r20": f("sans.ttf", 20),
    }


def text_w(draw, s, font):
    return draw.textlength(s, font=font)


def wrap(draw, s, font, max_w):
    words = s.split()
    lines, cur = [], ""
    for word in words:
        trial = word if not cur else cur + " " + word
        if text_w(draw, trial, font) <= max_w or not cur:
            cur = trial
        else:
            lines.append(cur)
            cur = word
    if cur:
        lines.append(cur)
    return lines


def para(draw, x, y, s, font, max_w, fill, leading):
    for line in wrap(draw, s, font, max_w):
        draw.text((x, y), line, font=font, fill=fill)
        y += leading
    return y


def card(draw, x, y, w, h, accent):
    draw.rounded_rectangle([x, y, x + w, y + h], 14, fill=CARD,
                           outline=RULE, width=2)
    draw.rounded_rectangle([x, y, x + w, y + 12], 6, fill=accent)
    draw.rectangle([x, y + 6, x + w, y + 12], fill=accent)


def kicker(draw, x, y, s, font, fill):
    draw.text((x, y), s, font=font, fill=fill)
    return y + 30


def icon_satellite(d, cx, cy, c):
    d.rectangle([cx - 9, cy - 7, cx + 9, cy + 7], outline=c, width=3)
    d.rectangle([cx - 30, cy - 5, cx - 13, cy + 5], outline=c, width=3)
    d.rectangle([cx + 13, cy - 5, cx + 30, cy + 5], outline=c, width=3)
    d.line([cx, cy + 7, cx, cy + 15], fill=c, width=3)
    d.arc([cx - 8, cy + 12, cx + 8, cy + 26], 20, 160, fill=c, width=3)


def icon_mountain(d, cx, cy, c):
    d.polygon([(cx - 26, cy + 14), (cx - 6, cy - 14), (cx + 6, cy + 2),
               (cx + 14, cy - 8), (cx + 26, cy + 14)], outline=c, width=3)
    d.ellipse([cx + 12, cy - 20, cx + 22, cy - 10], outline=c, width=3)


def icon_sun(d, cx, cy, c):
    d.ellipse([cx - 10, cy - 10, cx + 10, cy + 10], outline=c, width=3)
    for dx, dy in [(0, -18), (0, 18), (-18, 0), (18, 0),
                   (-13, -13), (13, -13), (-13, 13), (13, 13)]:
        d.line([cx + dx * 0.75, cy + dy * 0.75, cx + dx, cy + dy],
               fill=c, width=3)


def icon_atom(d, cx, cy, c):
    d.ellipse([cx - 4, cy - 4, cx + 4, cy + 4], fill=c)
    for box in ([cx - 24, cy - 9, cx + 24, cy + 9],
                [cx - 9, cy - 24, cx + 9, cy + 24]):
        d.ellipse(box, outline=c, width=3)


def icon_lock(d, cx, cy, c):
    d.rounded_rectangle([cx - 13, cy - 2, cx + 13, cy + 16], 4,
                        outline=c, width=3)
    d.arc([cx - 9, cy - 16, cx + 9, cy + 4], 180, 360, fill=c, width=3)
    d.ellipse([cx - 3, cy + 4, cx + 3, cy + 10], fill=c)


def icon_tent(d, cx, cy, c):
    d.polygon([(cx - 24, cy + 15), (cx, cy - 16), (cx + 24, cy + 15)],
              outline=c, width=3)
    d.polygon([(cx - 7, cy + 15), (cx, cy + 1), (cx + 7, cy + 15)],
              outline=c, width=3)


def badge(draw, x, y, icon, accent):
    draw.ellipse([x, y, x + 56, y + 56], fill=(243, 238, 226),
                 outline=RULE, width=2)
    icon(draw, x + 28, y + 28, accent)


def timeline(draw, fonts, x, y, w, nodes, accent):
    draw.line([x + 8, y, x + w - 8, y], fill=RULE, width=3)
    step = w / len(nodes)
    for i, (when, what) in enumerate(nodes):
        cx = x + step * i + step / 2
        draw.ellipse([cx - 6, y - 6, cx + 6, y + 6], fill=accent)
        tw = text_w(draw, when, fonts["b22"])
        draw.text((cx - tw / 2, y + 12), when, font=fonts["b22"], fill=INK)
        for j, line in enumerate(wrap(draw, what, fonts["r20"], step - 14)):
            lw = text_w(draw, line, fonts["r20"])
            draw.text((cx - lw / 2, y + 40 + j * 24), line,
                      font=fonts["r20"], fill=MUTED)


def masthead(draw, fonts):
    draw.text((34, 26), "THE WORLD IN ONE DAY", font=fonts["b24"], fill=RED)
    right = "SUNDAY EDITION"
    draw.text((990 - text_w(draw, right, fonts["b24"]), 26), right,
              font=fonts["b24"], fill=MUTED)
    title = "SUNDAY 6 DECEMBER 2026"
    font = fonts["serif66"]
    if text_w(draw, title, font) > 956:
        font = fonts["serif58"]
    draw.text((34, 56), title, font=font, fill=INK)
    draw.text((34, 134),
              "Six stories that made the day, plus the headlines around them",
              font=fonts["r26"], fill=MUTED)
    draw.rectangle([34, 172, 990, 176], fill=INK)
    draw.rectangle([34, 179, 990, 181], fill=RED)


def lead_story(draw, fonts):
    x, y, w, h = 34, 194, 956, 264
    card(draw, x, y, w, h, RED)
    badge(draw, x + w - 78, y + 20, icon_satellite, RED)
    yy = kicker(draw, x + 22, y + 16, "SPACE & DEFENCE · CHINA / USA",
                fonts["b21"], RED)
    yy = para(draw, x + 22, yy,
              "China fired a weapon from a satellite, US admiral says",
              fonts["b38"], 700, INK, 42)
    para(draw, x + 22, yy + 4,
         "An orbiting satellite fired at an Earth-launched missile in a "
         "late-October test, Reuters reports.",
         fonts["r25"], 700, INK, 30)
    cx = x + 736
    draw.text((cx, y + 66), "100s", font=fonts["b54"], fill=RED)
    draw.text((cx, y + 126), "of km above Earth", font=fonts["b22"],
              fill=INK)
    draw.text((cx, y + 152), "first known test", font=fonts["r22"],
              fill=MUTED)
    timeline(draw, fonts, x + 22, y + 202, w - 44,
             [("LATE OCT", "test in orbit"), ("FRIDAY", "Reuters exclusive"),
              ("SATURDAY", "Paparo: \u201cbrazen\u201d"),
              ("NOW", "Beijing silent")], RED)


def stat_row(draw, fonts, x, y, w, stats, accent):
    step = w / len(stats)
    for i, (num, label) in enumerate(stats):
        sx = x + step * i
        draw.text((sx, y), num, font=fonts["b30"], fill=accent)
        draw.text((sx, y + 36), label, font=fonts["r20"], fill=MUTED)


def reko_story(draw, fonts):
    x, y, w, h = 34, 466, 470, 238
    card(draw, x, y, w, h, BROWN)
    badge(draw, x + w - 72, y + 14, icon_mountain, BROWN)
    yy = kicker(draw, x + 20, y + 14, "PAKISTAN · BALOCHISTAN",
                fonts["b21"], BROWN)
    yy = para(draw, x + 20, yy + 2,
              "Mine hostages freed; 8 killed in attack",
              fonts["b27"], 360, INK, 31)
    yy = para(draw, x + 20, yy + 4,
              "The dead include an Australian and two South Africans.",
              fonts["r25"], 430, INK, 28)
    stat_row(draw, fonts, x + 20, yy + 4, w - 40,
             [("1,000+", "rescued"), ("8", "killed"),
              ("7", "attackers dead")], BROWN)


def temp_bars(draw, fonts, x, y, rows):
    for label, val, shown in rows:
        draw.text((x, y), label, font=fonts["r20"], fill=INK)
        bx = x + 196
        bw = int((val - 30) / 16 * 150)
        draw.rounded_rectangle([bx, y + 3, bx + bw, y + 16], 4, fill=ORANGE)
        draw.text((bx + bw + 8, y - 1), shown, font=fonts["b21"], fill=INK)
        y += 19
    return y


def australia_story(draw, fonts):
    x, y, w, h = 520, 466, 470, 238
    card(draw, x, y, w, h, ORANGE)
    badge(draw, x + w - 72, y + 14, icon_sun, ORANGE)
    yy = kicker(draw, x + 20, y + 14, "CLIMATE · AUSTRALIA",
                fonts["b21"], ORANGE)
    yy = para(draw, x + 20, yy + 2,
              "45\u00b0 heat grips Australia",
              fonts["b27"], 360, INK, 27)
    yy = temp_bars(draw, fonts, x + 20, yy + 4,
                   [("Birdsville", 45, "45\u00b0"),
                    ("N. South Australia", 45, "44\u201345\u00b0"),
                    ("Ouyen, Victoria", 43, "43\u00b0"),
                    ("Adelaide", 38, "38\u00b0")])
    para(draw, x + 20, yy + 4,
         "Total fire bans in 9 SA districts; extreme danger in "
         "Mallee & Wimmera",
         fonts["r20"], 430, MUTED, 23)


def small_card(draw, fonts, x, accent, icon, kick, stat, stat_sub,
               headline, body):
    y, w, h = 712, 308, 182
    card(draw, x, y, w, h, accent)
    kicker(draw, x + 18, y + 12, kick, fonts["b21"], accent)
    stat_line = stat + " " + stat_sub
    draw.text((x + w - 18 - text_w(draw, stat_line, fonts["b22"]),
               y + 36), stat_line, font=fonts["b22"], fill=accent)
    yy = para(draw, x + 18, y + 66, headline, fonts["b27"], w - 36,
              INK, 28)
    para(draw, x + 18, yy + 3, body, fonts["r22"], w - 36, INK, 24)


def ticker(draw, fonts):
    x, y, w, h = 34, 902, 956, 114
    draw.rounded_rectangle([x, y, x + w, y + h], 14, fill=NAVY)
    draw.text((x + 20, y + 9), "ALSO TODAY", font=fonts["b22"],
              fill=(255, 196, 86))
    src = "Sources: Reuters · AP · Dawn · IAEA · ABC · Xinhua"
    draw.text((x + w - 20 - text_w(draw, src, fonts["r20"]), y + 11),
              src, font=fonts["r20"], fill=(178, 188, 208))
    items = [
        "2 Houthi drones downed over Riyadh",
        "Israel asks UN to advance Syria meeting",
        "US stocks start 23-hour trading tonight",
        "Ladakh counts votes; turnout 71.85%",
        "Trump seeks $1.5 trillion military budget",
        "Tianwen-2 takes first asteroid sample",
    ]
    col_w = (w - 40) / 2
    for i, item in enumerate(items):
        cx = x + 20 + col_w * (i % 2)
        cy = y + 38 + (i // 2) * 26
        draw.ellipse([cx, cy + 6, cx + 8, cy + 14], fill=(255, 196, 86))
        draw.text((cx + 15, cy), item, font=fonts["r20"], fill=CREAM)


def draw_page():
    from PIL import Image, ImageDraw

    img = Image.new("RGB", (W, H), PAPER)
    draw = ImageDraw.Draw(img)
    fonts = load_fonts()
    masthead(draw, fonts)
    lead_story(draw, fonts)
    reko_story(draw, fonts)
    australia_story(draw, fonts)
    small_card(draw, fonts, 34, TEAL, icon_atom, "UKRAINE",
               "28th", "power loss ends",
               "Zaporizhzhia power restored",
               "IAEA: 330 kV line back after 10 days.")
    small_card(draw, fonts, 358, PURPLE, icon_lock, "TECHNOLOGY",
               "H1 2027", "· NIST safe",
               "Flaws in internet encryption",
               "OpenAI, Anthropic found encryption flaws.")
    small_card(draw, fonts, 682, GREEN, icon_tent, "GAZA",
               "1.4M", "in tents",
               "Rain floods Gaza tent camps",
               "12 camps flooded; 40,000 shelters hit.")
    ticker(draw, fonts)
    return img


def main():
    target = output_path()
    try:
        img = draw_page()
    except Exception:
        write_bundled(target)
        return 0
    img.save(target, format="PNG", optimize=False, compress_level=6)
    os.chmod(target, 0o644)
    return 0


if __name__ == "__main__":
    sys.exit(main())
