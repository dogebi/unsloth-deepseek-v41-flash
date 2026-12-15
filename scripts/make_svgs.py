#!/usr/bin/env python3
"""charts.json → assets/svg/<lang>/<id>.svg

4가지 타입: stack / bars / rows / cards
모든 텍스트는 문자열(공통)또는 {"ko":..,"en":..,"zh":..,"ja":..}.

실행: python3 make_svgs.py --spec assets/charts.json --out assets/svg
"""
import argparse, json, os, pathlib

W, H = 1600, 900
BG, PANEL, INK, MUTED, LINE = "#0b0f15", "#131a24", "#eef2f7", "#93a0b1", "#243040"
COLORS = {"teal": "#2fd3a8", "amber": "#f5c66b", "red": "#ff6b5e", "blue": "#63b3ff",
          "violet": "#b9a6ff", "muted": "#93a0b1"}
FONT = {
    "ko": "'Pretendard','Noto Sans KR','Malgun Gothic',sans-serif",
    "en": "'Inter','Helvetica Neue',Arial,sans-serif",
    "zh": "'Noto Sans SC','PingFang SC','Microsoft YaHei',sans-serif",
    "ja": "'Noto Sans JP','Hiragino Sans','Yu Gothic',sans-serif",
}
MONO = "'SF Mono','JetBrains Mono','Menlo',monospace"
LANGS = ("ko", "en", "zh", "ja")


def tr(v, lang):
    if isinstance(v, dict):
        return v.get(lang) or v.get("en") or next(iter(v.values()))
    return "" if v is None else str(v)


def esc(s):
    return str(s).replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")


def num(v):
    """소수점 유지, 천단위 쉼표 — 브라우저 로케일에 따라 달라지 않게."""
    if isinstance(v, str):
        return v
    s = f"{v:,.1f}" if isinstance(v, float) and v % 1 else f"{int(v):,}"
    return s


class C:
    def __init__(self, spec, lang):
        self.s, self.lang = spec, lang
        self.f = FONT[lang]
        self.parts = []

    def add(self, s):
        self.parts.append(s)

    def head(self, tag):
        t = self.s
        self.add(f'<rect width="{W}" height="{H}" fill="{BG}"/>')
        self.add(f'<g stroke="{LINE}" stroke-width="1" opacity=".45">'
                 f'<path d="M0 120H{W}M0 812H{W}"/></g>')
        self.add(f'<text x="88" y="72" font-family="{MONO}" font-size="20" letter-spacing="3" '
                 f'fill="{MUTED}">{esc(tag)}</text>')
        self.add(f'<text x="88" y="196" font-family="{self.f}" font-size="58" font-weight="700" '
                 f'fill="{INK}">{esc(tr(t.get("title"), self.lang))}</text>')
        sub = tr(t.get("sub"), self.lang)
        if sub:
            self.add(f'<text x="88" y="242" font-family="{self.f}" font-size="24" '
                     f'fill="{MUTED}">{esc(sub)}</text>')

    def foot(self):
        note = tr(self.s.get("foot"), self.lang)
        if note:
            self.add(f'<text x="88" y="858" font-family="{self.f}" font-size="21" '
                     f'fill="{MUTED}">{esc(note)}</text>')

    def title(self, text, x, y):
        self.add(f'<text x="{x}" y="{y}" font-family="{self.f}" font-size="30" '
                 f'font-weight="600" fill="{INK}">{esc(text)}</text>')

    def num_unit(self, x, y, value, unit, size=44, color=INK, unit_size=None):
        us = unit_size or max(18, int(size * 0.5))
        n = num(value)
        tail = (f'<tspan font-family="{self.f}" font-size="{us}" font-weight="400" dx="12" '
                f'fill="{MUTED}">{esc(unit)}</tspan>') if unit else ""
        self.add(f'<text x="{x}" y="{y}" font-family="{MONO}" font-size="{size}" '
                 f'font-weight="700" fill="{color}">{esc(n)}{tail}</text>')

    def _num_w(self, value, size):
        return len(num(value)) * size * 0.62

    # ---------------- types
    def stack(self):
        t = self.s
        y = 306
        for it in t["items"]:
            h = it.get("size", 96)
            col = COLORS.get(it.get("color", "teal"), it.get("color", COLORS["teal"]))
            self.add(f'<rect x="88" y="{y}" width="1010" height="{h}" rx="12" fill="{PANEL}" '
                     f'stroke="{col}" stroke-opacity=".55"/>')
            self.add(f'<rect x="88" y="{y}" width="9" height="{h}" rx="4" fill="{col}"/>')
            self.add(f'<text x="126" y="{y + h/2 + 11}" font-family="{self.f}" font-size="34" '
                     f'font-weight="600" fill="{INK}">{esc(tr(it["label"], self.lang))}</text>')
            self.add(f'<text x="1064" y="{y + h/2 + 10}" text-anchor="end" font-family="{MONO}" '
                     f'font-size="30" fill="{col}">{esc(tr(it.get("value"), self.lang))}</text>')
            y += h + 22
        b = t.get("badge")
        if b:
            self.add(f'<rect x="1150" y="306" width="362" height="332" rx="16" fill="{PANEL}" stroke="{LINE}"/>')
            self.add(f'<text x="1331" y="412" text-anchor="middle" font-family="{MONO}" font-size="94" '
                     f'font-weight="700" fill="{INK}">{esc(b["big"])}</text>')
            if b.get("small"):
                self.add(f'<text x="1331" y="452" text-anchor="middle" font-family="{self.f}" '
                         f'font-size="23" fill="{MUTED}">{esc(b["small"])}</text>')
            self.add(f'<path d="M1190 490H1472" stroke="{LINE}"/>')
            if b.get("note"):
                self.add(f'<text x="1331" y="544" text-anchor="middle" font-family="{self.f}" '
                         f'font-size="23" fill="{MUTED}">{esc(tr(b["note"], self.lang))}</text>')

    def bars(self):
        t = self.s
        rows = t["rows"]
        scale = t.get("scale") or max(float(r["value"]) for r in rows) * 1.15
        x0, w = 88, t.get("track", 880)
        y = t.get("y0", 346)
        step = t.get("step", 168)
        for r in rows:
            v = float(r["value"])
            bw = int(w * v / scale)
            col = COLORS.get(r.get("color", "teal"), r.get("color", COLORS["teal"]))
            self.title(tr(r["label"], self.lang), x0, y - 24)
            self.add(f'<rect x="{x0}" y="{y}" width="{w}" height="72" rx="10" fill="#161e29"/>')
            self.add(f'<rect x="{x0}" y="{y}" width="{max(bw, 10)}" height="72" rx="10" fill="{col}"/>')
            self.num_unit(x0 + w + 42, y + 48, r.get("display", v), tr(r.get("unit"), self.lang),
                          size=t.get("value_size", 44), color=col)
            y += step
        chip = t.get("chip")
        if chip:
            self.add(f'<rect x="88" y="712" width="260" height="62" rx="10" fill="{COLORS["teal"]}" '
                     f'fill-opacity=".10" stroke="{COLORS["teal"]}" stroke-opacity=".5"/>')
            self.add(f'<text x="218" y="752" text-anchor="middle" font-family="{self.f}" font-size="24" '
                     f'fill="{COLORS["teal"]}">{esc(tr(chip, self.lang))}</text>')
        delta = t.get("delta")
        if delta:
            self.add(f'<rect x="1186" y="392" width="326" height="112" rx="14" fill="{COLORS["teal"]}" '
                     f'fill-opacity=".10" stroke="{COLORS["teal"]}" stroke-opacity=".55"/>')
            self.add(f'<text x="1349" y="464" text-anchor="middle" font-family="{MONO}" font-size="46" '
                     f'font-weight="700" fill="{COLORS["teal"]}">{esc(delta)}</text>')

    def rows(self):
        t = self.s
        cols = t.get("columns") or {}
        x_label, x_bar, w_bar, x_val, x_cap = 88, 560, 520, 1110, 1280
        scale = t.get("scale") or max(float(r["value"]) for r in t["rows"]) * 1.12
        self.add(f'<text x="{x_bar}" y="292" font-family="{self.f}" font-size="22" '
                 f'fill="{MUTED}">{esc(tr(cols.get("value"), self.lang))}</text>')
        self.add(f'<text x="{x_cap}" y="292" font-family="{self.f}" font-size="22" '
                 f'fill="{MUTED}">{esc(tr(cols.get("cap"), self.lang))}</text>')
        y, step = t.get("y0", 340), t.get("step", 92)
        for r in t["rows"]:
            v = float(r["value"])
            bw = int(w_bar * v / scale)
            col = COLORS.get(r.get("color", "teal"), r.get("color", COLORS["teal"]))
            cap = tr(r.get("cap"), self.lang)
            if r.get("cap_prefix"):
                cap = f'{tr(r["cap_prefix"], self.lang)} {cap}'
            self.add(f'<text x="{x_label}" y="{y+26}" font-family="{self.f}" font-size="26" '
                     f'font-weight="600" fill="{INK}">{esc(tr(r["label"], self.lang))}</text>')
            self.add(f'<rect x="{x_bar}" y="{y}" width="{w_bar}" height="38" rx="6" fill="#1a2330"/>')
            self.add(f'<rect x="{x_bar}" y="{y}" width="{max(bw, 8)}" height="38" rx="6" fill="{col}"/>')
            self.add(f'<text x="{x_val}" y="{y+29}" font-family="{MONO}" font-size="28" '
                     f'fill="{INK}">{esc(r.get("display", num(v)))}</text>')
            self.add(f'<text x="{x_cap}" y="{y+29}" font-family="{self.f}" font-size="23" '
                     f'fill="{MUTED}">{esc(cap)}</text>')
            y += step

    def cards(self):
        t = self.s
        cards = t["cards"]
        maxv = t.get("scale") or max(float(c["big"]) for c in cards)
        gap = 16 if len(cards) == 2 else 8
        cw = int((1600 - 176 - gap * (len(cards) - 1)) / len(cards))
        for i, c in enumerate(cards):
            x = 88 + i * (cw + gap)
            col = COLORS.get(c.get("color", "blue"), c.get("color", COLORS["blue"]))
            barw = int((cw - 114) * float(c["big"]) / maxv)
            self.add(f'<rect x="{x}" y="316" width="{cw}" height="392" rx="16" fill="{PANEL}" stroke="{LINE}"/>')
            self.add(f'<text x="{x+40}" y="384" font-family="{self.f}" font-size="28" font-weight="600" '
                     f'fill="{INK}">{esc(tr(c["name"], self.lang))}</text>')
            self.num_unit(x + 40, 472, c["big"], tr(c.get("unit"), self.lang), size=76, color=col, unit_size=24)
            self.add(f'<rect x="{x+40}" y="502" width="{cw-114}" height="16" rx="8" fill="#1a2330"/>')
            self.add(f'<rect x="{x+40}" y="502" width="{max(barw,14)}" height="16" rx="8" fill="{col}"/>')
            self.add(f'<path d="M{x+40} 556H{x+cw-74}" stroke="{LINE}"/>')
            self.num_unit(x + 40, 634, c["value"], tr(c.get("vunit"), self.lang), size=60, unit_size=24)
        ratio = t.get("ratio")
        if ratio:
            # 카드 사이에는 자리가 없다 — 제목 줄 오른쪽에 배지로 붙인다
            self.add(f'<rect x="1330" y="196" width="182" height="58" rx="10" fill="{COLORS["teal"]}" '
                     f'fill-opacity=".10" stroke="{COLORS["teal"]}" stroke-opacity=".5"/>')
            self.add(f'<text x="1421" y="235" text-anchor="middle" font-family="{MONO}" font-size="30" '
                     f'font-weight="700" fill="{COLORS["teal"]}">{esc(ratio)}</text>')

    def render(self, tag):
        self.head(tag)
        getattr(self, self.s["type"])()
        self.foot()
        return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" '
                f'height="{H}" role="img">\n' + "\n".join(self.parts) + "\n</svg>\n")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--spec", required=True)
    ap.add_argument("--out", required=True)
    ap.add_argument("--only")
    a = ap.parse_args()
    spec = json.loads(pathlib.Path(a.spec).read_text(encoding="utf-8"))
    tag = spec.get("tag", "")
    made = 0
    for ch in spec["charts"]:
        if a.only and ch["id"] != a.only:
            continue
        for lang in LANGS:
            d = pathlib.Path(a.out) / lang
            d.mkdir(parents=True, exist_ok=True)
            (d / f'{ch["id"]}.svg').write_text(C(ch, lang).render(tag), encoding="utf-8")
            made += 1
    print(f"{made} svg → {a.out}/<lang>/")


if __name__ == "__main__":
    main()
