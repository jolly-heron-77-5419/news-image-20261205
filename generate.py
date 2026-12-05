#!/usr/bin/env python3
"""Draw entry.png: a newspaper front page summing up Saturday 5 December 2026.

Deterministic: fixed text, fixed layout, no timestamps, no randomness.
Running it twice produces byte-identical PNG output.
Requires Pillow and the DejaVu fonts shipped with most Linux systems.
"""
import textwrap

from PIL import Image, ImageDraw, ImageFont

W, H = 1024, 1024
PAPER = (247, 243, 234)
INK = (18, 18, 18)
RED = (158, 24, 24)
NAVY = (22, 38, 66)
GREY = (90, 86, 78)
RULE = (120, 116, 108)

SERIF = "/usr/share/fonts/truetype/dejavu/DejaVuSerif.ttf"
SERIF_B = "/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf"
SANS = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"
SANS_B = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"


def font(path, size):
    return ImageFont.truetype(path, size)


def wrap(draw, text, fnt, max_w):
    """Greedy word wrap measured with the real font; returns a list of lines."""
    words = text.split()
    lines, cur = [], ""
    for w in words:
        trial = (cur + " " + w).strip()
        if draw.textlength(trial, font=fnt) <= max_w:
            cur = trial
        else:
            if cur:
                lines.append(cur)
            cur = w
    if cur:
        lines.append(cur)
    return lines


def draw_block(draw, x, y, w, kicker, headline, summary, kicker_color,
               head_size=25, sum_size=16, head_lines=2, sum_lines=3):
    """One story block: coloured kicker, bold headline, short summary."""
    kf = font(SANS_B, 14)
    hf = font(SERIF_B, head_size)
    sf = font(SERIF, sum_size)
    draw.rectangle([x, y, x + 34, y + 5], fill=kicker_color)
    draw.text((x, y + 10), kicker, font=kf, fill=kicker_color)
    cy = y + 32
    for line in wrap(draw, headline, hf, w)[:head_lines]:
        draw.text((x, cy), line, font=hf, fill=INK)
        cy += head_size + 6
    cy += 4
    for line in wrap(draw, summary, sf, w)[:sum_lines]:
        draw.text((x, cy), line, font=sf, fill=(52, 50, 46))
        cy += sum_size + 7
    return cy


def main():
    img = Image.new("RGB", (W, H), PAPER)
    d = ImageDraw.Draw(img)
    mx = 40  # margin

    # --- masthead ---
    title = "THE WORLD IN ONE PAGE"
    tf = font(SERIF_B, 58)
    tw = d.textlength(title, font=tf)
    d.text(((W - tw) / 2, 26), title, font=tf, fill=INK)
    d.line([(mx, 104), (W - mx, 104)], fill=RULE, width=2)
    date_line = "SATURDAY 5 DECEMBER 2026  ·  ONE DAY, SIX STORIES"
    df = font(SANS_B, 17)
    dw = d.textlength(date_line, font=df)
    d.text(((W - dw) / 2, 116), date_line, font=df, fill=RED)
    d.line([(mx, 148), (W - mx, 148)], fill=INK, width=3)

    # --- lead story: Kyiv ---
    y = draw_block(
        d, mx, 166, W - 2 * mx,
        "UKRAINE  ·  KYIV",
        "Kyiv struck again on a fourth day of bombardment",
        "Russian missiles and drones hit the capital late on Friday, damaging "
        "the public broadcaster's headquarters and homes in the Dnipro district. "
        "At least two people were killed and a dozen hurt, on the city's day of "
        "mourning for 14 killed in the two days before.",
        RED, head_size=30, sum_size=17, head_lines=1, sum_lines=3)
    d.line([(mx, y + 14), (W - mx, y + 14)], fill=RULE, width=1)

    # --- five more stories, two columns x three rows ---
    stories = [
        ("PAKISTAN", RED,
         "Hostages seized at Barrick's giant copper mine",
         "Militants stormed a camp at the Reko Diq project in Balochistan and "
         "took several people hostage, including foreign nationals. Troops "
         "launched a rescue operation."),
        ("UNITED STATES", NAVY,
         "Fort Hood gunman to face firing squad today",
         "The Supreme Court cleared the way for the Army's first execution in "
         "65 years. Nidal Hasan, who killed 13 soldiers in 2009, is set to die "
         "at 1 p.m. in Texas."),
        ("CUBA", RED,
         "Leaflet plane flies over Havana; Cuba cries foul",
         "A small plane dropped leaflets calling for free elections over the "
         "capital, and a Cuban military jet scrambled after it. Havana called "
         "it a \u201cflagrant violation\u201d of its airspace."),
        ("MARKETS", NAVY,
         "Bitcoin crashes below $50,000 as stocks slide",
         "Bitcoin fell to about $45,000, its lowest since 2024, as crypto "
         "tumbled on encryption fears. The Dow fell 391 points; the S&P 500 "
         "lost 1.5%."),
        ("RUSSIA", RED,
         "Blast kills five at secret nuclear arms centre",
         "A gunpowder charge detonated at the Sarov research centre, killing "
         "five staff. Officials say no nuclear material was involved and "
         "radiation levels are normal."),
        ("ALSO IN THE NEWS", GREY,
         "China's satellite weapon test; Lagarde to lead WEF",
         "China fired a weapon from a satellite at a missile in a first-known "
         "test. Christine Lagarde was named World Economic Forum chief, and 23 "
         "migrants died as a boat sank off Tunisia."),
    ]
    col_w = (W - 2 * mx - 36) // 2
    grid_y = y + 30
    row_h = 176
    for i, (kicker, color, head, summ) in enumerate(stories):
        cx = mx + (i % 2) * (col_w + 36)
        cy = grid_y + (i // 2) * row_h
        if i % 2 == 1:
            d.line([(mx + col_w + 18, cy + 4), (mx + col_w + 18, cy + row_h - 22)],
                   fill=RULE, width=1)
        draw_block(d, cx, cy, col_w, kicker, head, summ, color,
                   head_size=23, sum_size=15, head_lines=2, sum_lines=3)

    # --- market ticker strip ---
    ty = grid_y + 3 * row_h + 6
    d.rectangle([mx, ty, W - mx, ty + 52], fill=NAVY)
    ticker = ("GOLD $3,769/oz  \u25b2 1%    DOW 50,766  \u25bc 391    "
              "S&P 500 7,297  \u25bc 1.5%    NASDAQ 24,187  \u25bc 2.4%    "
              "BITCOIN ~$45,000")
    tk_size = 19
    while tk_size > 10:
        tkf = font(SANS_B, tk_size)
        tkw = d.textlength(ticker, font=tkf)
        if tkw <= W - 2 * mx - 16:
            break
        tk_size -= 1
    d.text(((W - tkw) / 2, ty + 14), ticker, font=tkf, fill=(255, 255, 255))

    # --- footer: sources ---
    fy = ty + 66
    d.line([(mx, fy), (W - mx, fy)], fill=RULE, width=1)
    foot = ("Sources: Reuters, CNN, BBC, Al Jazeera, The Straits Times, "
            "LIGA.net, Economic Times, Finnhub \u2014 all events of "
            "Saturday 5 December 2026.")
    ff = font(SANS, 13)
    for line in wrap(d, foot, ff, W - 2 * mx):
        d.text((mx, fy + 10), line, font=ff, fill=GREY)
        fy += 20

    img.save("entry.png", format="PNG", optimize=True)
    print("wrote entry.png", img.size)


if __name__ == "__main__":
    main()
