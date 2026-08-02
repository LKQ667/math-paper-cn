# -*- coding: utf-8 -*-
"""SVG 文本重叠检测 v2：解析 style 字号与文本锚点，仅报告同一 axes 组内的真实重叠。"""
import sys, glob, math, re
from pathlib import Path
import xml.etree.ElementTree as ET

sys.stdout.reconfigure(encoding="utf-8")

def parse_transform(s):
    dx, dy, sx, sy, rot = 0.0, 0.0, 1.0, 1.0, 0.0
    if not s:
        return dx, dy, sx, sy, rot
    for m in re.finditer(r"(translate|scale|matrix|rotate)\(([^)]*)\)", s):
        kind, args = m.group(1), [float(x) for x in m.group(2).replace(",", " ").split()]
        if kind == "translate" and len(args) >= 2:
            dx += args[0]; dy += args[1]
        elif kind == "scale" and len(args) >= 1:
            sx *= args[0]; sy *= args[1] if len(args) > 1 else args[0]
        elif kind == "matrix" and len(args) >= 6:
            dx += args[4]; dy += args[5]
            sx *= math.hypot(args[0], args[1])
            sy *= math.hypot(args[2], args[3])
            rot = math.degrees(math.atan2(args[1], args[0])) if args[0] or args[1] else 0.0
        elif kind == "rotate" and len(args) >= 1:
            rot += args[0]
    return dx, dy, sx, sy, rot

def style_fs(style):
    m = re.search(r"font-size:\s*([\d.]+)(?:px|pt)", style or "")
    return float(m.group(1)) if m else None

def style_anchor(style, kind):
    m = re.search(kind + r":\s*(\w+)", style or "")
    return m.group(1) if m else None

def glyph_w(ch, fs):
    o = ord(ch)
    if o >= 0x2E80:
        return fs
    if o == 0x20:
        return fs * 0.3
    if ch in "il1.,:;'|![](){}`~^I":
        return fs * 0.30
    return fs * 0.55

def text_bbox(x, y, content, fs, ha, va):
    w = sum(glyph_w(c, fs) for c in content)
    if ha == "middle":
        x0, x1 = x - w / 2, x + w / 2
    elif ha == "end":
        x0, x1 = x - w, x
    else:
        x0, x1 = x, x + w
    if va == "middle":
        y0, y1 = y - fs * 0.6, y + fs * 0.4
    elif va == "top":
        y0, y1 = y, y + fs
    elif va == "bottom":
        y0, y1 = y - fs, y
    else:
        y0, y1 = y - fs * 0.82, y + fs * 0.22
    return x0, y0, x1, y1

def overlap_frac(b1, b2):
    x0 = max(b1[0], b2[0]); y0 = max(b1[1], b2[1])
    x1 = min(b1[2], b2[2]); y1 = min(b1[3], b2[3])
    inter = max(0.0, x1 - x0) * max(0.0, y1 - y0)
    if inter <= 0:
        return 0.0
    a1 = (b1[2] - b1[0]) * (b1[3] - b1[1])
    a2 = (b2[2] - b2[0]) * (b2[3] - b2[1])
    return inter / min(a1, a2)

def scan(path):
    root = ET.parse(path).getroot()
    texts = []  # (bbox, content, axes_id)
    def walk(el, pdx, pdy, psx, psy, pfs, anchor_id, prot):
        t = el.get("transform")
        rot_cur = prot
        if t:
            dx, dy, sx, sy, rot = parse_transform(t)
            pdx += dx; pdy += dy; psx *= sx; psy *= sy
            rot_cur = prot + rot
        tag = el.tag.rsplit("}", 1)[-1]
        aid = anchor_id
        if el.get("id") and (el.get("id", "").startswith("axes_") or el.get("id", "").startswith("figure")):
            aid = el.get("id")
        if tag == "text":
            if abs(rot_cur) % 180 > 45 and abs(rot_cur) % 180 < 135:
                return
            fs = style_fs(el.get("style"))
            if fs is None:
                fs = pfs or 7.0
            fs_abs = fs * psy
            x = float(el.get("x", "0")) * psx + pdx
            y = float(el.get("y", "0")) * psy + pdy
            style = el.get("style", "")
            ha = style_anchor(style, "text-anchor") or "start"
            va = style_anchor(style, "dominant-baseline") or style_anchor(style, "alignment-baseline") or "baseline"
            box, content = None, None
            tspans = el.findall(".//{*}tspan") or [el]
            for ts in tspans:
                tx = x if not ts.get("x") else float(ts.get("x")) * psx + pdx
                if ts.get("y"):
                    ty = float(ts.get("y")) * psy + pdy
                elif ts.get("dy"):
                    ty = y + float(ts.get("dy")) * psy
                else:
                    ty = y
                tfs = fs_abs
                tstyle = ts.get("style", "")
                tfs_attr = style_fs(tstyle)
                if tfs_attr:
                    tfs = tfs_attr * psy
                tha = style_anchor(tstyle, "text-anchor") or ha
                tva = style_anchor(tstyle, "dominant-baseline") or va
                tc = "".join(ts.itertext()).strip()
                if not tc:
                    continue
                bb = text_bbox(tx, ty, tc, tfs, tha, tva)
                box = bb if box is None else (
                    min(box[0], bb[0]), min(box[1], bb[1]),
                    max(box[2], bb[2]), max(box[3], bb[3]))
                content = tc if content is None else content + " / " + tc
            if box and content:
                texts.append((box, content, aid))
            return
        nfs = pfs
        fs = style_fs(el.get("style"))
        if fs:
            nfs = fs
        for c in el:
            walk(c, pdx, pdy, psx, psy, nfs, aid, rot_cur)
    for c in root:
        walk(c, 0.0, 0.0, 1.0, 1.0, None, None, 0.0)
    overlaps = []
    for i in range(len(texts)):
        for j in range(i + 1, len(texts)):
            b1, c1, g1 = texts[i]
            b2, c2, g2 = texts[j]
            if g1 is not None and g2 is not None and g1 != g2:
                continue
            frac = overlap_frac(b1, b2)
            if frac > 0.18:
                overlaps.append((frac, c1, c2, g1, g2))
    return sorted(overlaps, key=lambda t: -t[0])

if __name__ == "__main__":
    import argparse
    ap = argparse.ArgumentParser()
    ap.add_argument("--dump", help="SVG 文件：转储所有文本坐标")
    args = ap.parse_args()
    if args.dump:
        root = ET.parse(args.dump).getroot()
        out = []

        def walk(el, pdx, pdy, psx, psy, pfs, anchor_id, prot):
            t = el.get("transform")
            rot_cur = prot
            if t:
                dx, dy, sx, sy, rot = parse_transform(t)
                pdx += dx; pdy += dy; psx *= sx; psy *= sy
                rot_cur = prot + rot
            tag = el.tag.rsplit("}", 1)[-1]
            aid = anchor_id
            if el.get("id") and (el.get("id", "").startswith("axes_") or el.get("id", "").startswith("figure")):
                aid = el.get("id")
            if tag == "text":
                if abs(rot_cur) % 180 > 45 and abs(rot_cur) % 180 < 135:
                    return
                fs = style_fs(el.get("style")) or pfs or 7.0
                fs_abs = fs * psy
                x = float(el.get("x", "0")) * psx + pdx
                y = float(el.get("y", "0")) * psy + pdy
                style = el.get("style", "")
                ha = style_anchor(style, "text-anchor") or "start"
                va = style_anchor(style, "dominant-baseline") or style_anchor(style, "alignment-baseline") or "baseline"
                content = "".join(el.itertext()).strip()
                if content:
                    bb = text_bbox(x, y, content, fs_abs, ha, va)
                    out.append((bb, content, aid, fs_abs))
                return
            nfs = style_fs(el.get("style")) or pfs
            for c in el:
                walk(c, pdx, pdy, psx, psy, nfs, aid, rot_cur)

        for c in root:
            walk(c, 0.0, 0.0, 1.0, 1.0, None, None, 0.0)
        for bb, content, g, fs in out:
            print(f"[{g}] fs={fs:.1f} ({bb[0]:.1f},{bb[1]:.1f})-({bb[2]:.1f},{bb[3]:.1f}) '{content[:44]}'")
        sys.exit(0)
    base = Path(r"F:\github装饰\math-paper-cn\演示图片")
    total = 0
    for svg in sorted(glob.glob(str(base / "fig*.svg"))):
        name = Path(svg).stem
        if name.startswith("fig_q"):
            continue
        ov = scan(svg)
        if ov:
            total += len(ov)
            print(f"=== {name} ({len(ov)}) ===")
            for frac, c1, c2, g1, g2 in ov[:10]:
                print(f"  [{frac:.0%}] '{c1[:22]}' vs '{c2[:22]}'")
    print(f"\n共 {total} 处疑似重叠")
